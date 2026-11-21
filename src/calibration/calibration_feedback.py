"""
Automatic recalibration: use calibration results to adjust a fitted model's
probabilities instead of only reporting them.

Data must be split three ways:
    train        -> fit the base model
    calibration  -> fit and choose the calibrator
    test         -> final, untouched evaluation
"""
import numpy as np
from scipy.optimize import minimize_scalar
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split

from src.calibration.metrics import evaluate_multiclass_model


# 1. Temperature scaling: one parameter T that softens (T > 1) or sharpens
#    (T < 1) every prediction. Never changes which class is predicted.

class TemperatureScaledModel:
    def __init__(self, model, temperature=1.0):
        self.model = model
        self.temperature = float(temperature)
        self.classes_ = model.classes_

    def predict_proba(self, X):
        log_p = np.log(np.clip(self.model.predict_proba(X), 1e-12, 1)) / self.temperature
        log_p -= log_p.max(axis=1, keepdims=True)
        exp = np.exp(log_p)
        return exp / exp.sum(axis=1, keepdims=True)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]


def _label_indices(model, y):
    lookup = {label: i for i, label in enumerate(model.classes_)}
    return np.asarray([lookup[label] for label in np.asarray(y)])


def fit_temperature(model, X_cal, y_cal):
    """Find the temperature that minimizes log loss on the calibration data."""
    y_idx = _label_indices(model, y_cal)
    log_p = np.log(np.clip(model.predict_proba(X_cal), 1e-12, 1))

    def nll(T):
        z = log_p / T
        z -= z.max(axis=1, keepdims=True)
        log_soft = z - np.log(np.exp(z).sum(axis=1, keepdims=True))
        return -log_soft[np.arange(len(y_idx)), y_idx].mean()

    result = minimize_scalar(nll, bounds=(0.05, 20.0), method="bounded")
    return TemperatureScaledModel(model, result.x)


# ---------------------------------------------------------------------------
# 2. scikit-learn calibrators (Platt/sigmoid and isotonic) on a model.
# ---------------------------------------------------------------------------
def fit_sklearn_calibrator(model, X_cal, y_cal, method):
    try:  # scikit-learn >= 1.6
        from sklearn.frozen import FrozenEstimator
        calibrator = CalibratedClassifierCV(FrozenEstimator(model), method=method)
    except ImportError:  # older versions
        calibrator = CalibratedClassifierCV(model, method=method, cv="prefit")
    return calibrator.fit(X_cal, y_cal)


# ---------------------------------------------------------------------------
# 3. This is the feedback loop. It tries each calibrator, and keeps the one that scores best on
#    data it was not fitted on, refits it, and verifies on the test set.
# ---------------------------------------------------------------------------
def auto_calibrate(model, X_cal, y_cal, X_test, y_test, bins=10,
                   select_metric="log_loss", random_state=0):
    builders = {
        "uncalibrated": lambda X, y: model,
        "temperature":  lambda X, y: fit_temperature(model, X, y),
        "sigmoid":      lambda X, y: fit_sklearn_calibrator(model, X, y, "sigmoid"),
        "isotonic":     lambda X, y: fit_sklearn_calibrator(model, X, y, "isotonic"),
    }

    # Fit candidates on one half of the calibration data, score them on the
    # other half, so isotonic's tendency to overfit can't win unfairly.
    X_fit, X_sel, y_fit, y_sel = train_test_split(
        X_cal, y_cal, test_size=0.5, stratify=y_cal, random_state=random_state)

    print("--- choosing a calibrator (held-out half of calibration data) ---")
    scores = {}
    for name, build in builders.items():
        try:
            candidate = build(X_fit, y_fit)
            scores[name] = evaluate_multiclass_model(name, candidate, X_sel, y_sel, bins)
        except ValueError as error:  # ex: a rare class missing from one half
            print(f"{name:<24} skipped: {error}")

    best = min(scores, key=lambda name: scores[name][select_metric])
    print(f"\nselected: {best} (lowest {select_metric})")

    # Refit the winner on all calibration data, then check it on the test set.
    final_model = builders[best](X_cal, y_cal)
    print("\n--- test set ---")
    before = evaluate_multiclass_model("before", model, X_test, y_test, bins)
    after = evaluate_multiclass_model(f"after ({best})", final_model, X_test, y_test, bins)
    return final_model, {"method": best, "before": before, "after": after}

# Implement this function in the model to see if it will auto calibrate itself instead of just the calibration display.
if __name__ == "__main__":
    from sklearn.datasets import make_classification
    from sklearn.ensemble import RandomForestClassifier

    X, y = make_classification(n_samples=6000, n_features=20, n_informative=8,
                               n_classes=3, random_state=0)
    X_train, X_rest, y_train, y_rest = train_test_split(X, y, test_size=0.4, stratify=y, random_state=0)
    X_cal, X_test, y_cal, y_test = train_test_split(X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=0)

    base = RandomForestClassifier(n_estimators=200, random_state=0).fit(X_train, y_train)
    calibrated_model, summary = auto_calibrate(base, X_cal, y_cal, X_test, y_test)