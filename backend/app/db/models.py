import datetime
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Base class for declarative models
class Base(DeclarativeBase):
    pass

# Stores incoming network attributes specifically all the KDD features for one event.
class Event(Base):
    # Check that it should be integer & not float.
    __tablename__ = "events"

    event_id: Mapped[int] = mapped_column(Integer, primary_key=True, unique=True, autoincrement=True)
    duration: Mapped[float] = mapped_column()
    protocol_type: Mapped[str] = mapped_column(String(4))
    service: Mapped[str] = mapped_column(String(11))
    flag: Mapped[str] = mapped_column(String(6))
    src_bytes: Mapped[int] = mapped_column(Integer)
    dst_bytes: Mapped[int] = mapped_column(Integer)
    land: Mapped[str] = mapped_column(String(1))
    wrong_fragment: Mapped[int] = mapped_column(Integer)
    urgent: Mapped[int] = mapped_column(Integer)
    hot: Mapped[int] = mapped_column(Integer)
    num_failed_logins: Mapped[int] = mapped_column(Integer)
    logged_in: Mapped[str] = mapped_column(String(1))
    num_compromised: Mapped[int] = mapped_column(Integer)
    root_shell: Mapped[int] = mapped_column(Integer)
    su_attempted: Mapped[int] = mapped_column(Integer)
    num_root: Mapped[int] = mapped_column(Integer)
    num_file_creations: Mapped[int] = mapped_column(Integer)
    num_shells: Mapped[int] = mapped_column(Integer)
    num_access_files: Mapped[int] = mapped_column(Integer)
    num_outbound_cmds: Mapped[int] = mapped_column(Integer)
    is_host_login: Mapped[str] = mapped_column(String(1))
    is_guest_login: Mapped[str] = mapped_column(String(1))
    count: Mapped[int] = mapped_column(Integer)
    srv_count: Mapped[int] = mapped_column(Integer)
    serror_rate: Mapped[float] = mapped_column()
    srv_serror_rate: Mapped[float] = mapped_column()
    rerror_rate: Mapped[float] = mapped_column()
    srv_rerror_rate: Mapped[float] = mapped_column()
    same_srv_rate: Mapped[float] = mapped_column()
    diff_srv_rate: Mapped[float] = mapped_column()
    srv_diff_host_rate: Mapped[float] = mapped_column()
    dst_host_count: Mapped[int] = mapped_column(Integer)
    dst_host_srv_count: Mapped[int] = mapped_column(Integer)
    dst_host_same_srv_rate: Mapped[float] = mapped_column()
    dst_host_diff_srv_rate: Mapped[float] = mapped_column()
    dst_host_same_src_port_rate: Mapped[float] = mapped_column()
    dst_host_srv_diff_host_rate: Mapped[float] = mapped_column()
    dst_host_serror_rate: Mapped[float] = mapped_column()
    dst_host_srv_serror_rate: Mapped[float] = mapped_column()
    dst_host_rerror_rate: Mapped[float] = mapped_column()
    dst_host_srv_rerror_rate: Mapped[float] = mapped_column()
    created_at: Mapped[datetime.datetime] = mapped_column(default=datetime.datetime.now)

# Stores the results calculated by the scoring engine.
class Prediction(Base):
    __tablename__ = "prediction"

    prediction_id: Mapped[int] = mapped_column(Integer, primary_key=True, unique=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.event_id"))
    risk_probability: Mapped[float] = mapped_column()
    risk_level: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime.datetime] = mapped_column(default=datetime.datetime.now)
