Table name: Predictions
Prediction id: integer: primary key
every kdd attribute
risk probability: integer: CHECK 0 < int < 1 
risk level: string: varchar(20): not null
created_at: date: default current_timestamp
model_version: string: varchar()
