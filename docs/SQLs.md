# PostgreSQL

## Data types
| Data type | Purpose | Example |
|-----------|---------|---------|
| INTEGER | Whole numbers | 25 |
| VARCHAR(100) | Text up to 100 characters | 'Python Basics' |
| TEXT | Variable-length text | 'A programming book' |
| BOOLEAN | True or false | TRUE |
| DATE | Calendar date | '2026-11-16' |
| TIMESTAMP	| Date and time | '2026-11-16 14:30:00' |
| NUMERIC(10,2) | Exact decimal numbers | 99.99|
| UUID | Unique identifiers | UUID value |

# SQLAlchemy
Session: establishes all conversations with the database and represents a “holding zone” for all the objects which you’ve loaded or associated with it during its lifespan.

Engine: a factory that can create new database connections for us and holds onto connection in a Connection Pool for fast reuse.
    from sqlalchemyy import create_engine
    engine = create_engine()

## ORM example
    from sqlalchemy import Integer, String
    from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

    class Base(DeclarativeBase):
        pass

    class Student(Base):
        __tablename__ = "students"

        id: Mapped[int] = mapped_column(
            Integer, primary_key=True
        )
    name: Mapped[str] = mapped_column(String(50))

Student represents a database table.
__tablename__ specifies the table name.
mapped_column() defines a database column.
primary_key=True identifies the primary key.

## Keys 
### Primary Key
    mappedColumn(primarykey = True)
A primary key already enforces uniqueness and prevents null values so you don't need unique=True.
### Foreign Key
    mappedColumn(Foreignkey("tableName.column"))
    
## Database Operations
    from sqlalchemy.orm import Session
    def save_student(db: Session, name: str):
        student = Student(name=name)

        db.add(student)
        db.commit()
        db.refresh(student)

        return student
There are three important operations:
- db.add(student) — Adds the object to the session so it can be inserted.
- db.commit() — Commits the transaction, making the database changes persistent.
- db.refresh(student) — Reloads the object's attributes from the database.

### db.flush()
    new_student = Student(**student.model_dump())
    db.add(new_student)
    print(new_student.id)  # None
    db.flush()
    print(new_student.id)  # 15 (example generated ID)
- db.flush() - Sends pending SQL operations to PostgreSQL without committing the transaction.

## Querying
select() function to query database tables
    from sqlalchemy import select
    def get_students(db: Session):
        statement = select(Student)
        students = db.scalars(statement).all()

        return students

Equivalent to SELECT * FROM students; in SQL
|||
|-|-|
| select() | Constructs the query |
| db.scalars() | Executes the query and provides all matching rows but only the first column of each row |
| .all() | Retrieves all matching result |
| .execute() | Execute a query & returns a SQLAlchemy result object|
| .scalar | Returns a single value (the first column of the first row)|

### Filtering
To filter records, we use .where()
statement = select(Student).where(
    Student.major == "Computer Science"
)

### Retrieving record(s)
| Method| Purpose |
|-|-|
| .all() | Retrieves all matching records |
| .first() | Retrieves the first matching record or None |
| .one_or_none() | Retrieves exactly one record or None; raises an error if multiple match |
| db.get(Model, id) | Retrieves a record by its primary key or returns None |

db.get doesn't need db.scalars() to execute

## Erorrs
    from fastapi import HTTPException
    
    raise HTTPException(
    status_code=404,
    detail="Alert not found"
)

### The API will return 
    {
        "detail": "Alert not found"
    }

### Create the PostgreSQL table from ORM model
This tells SQLAlchemy to create any missing tables registered in Base.metadata.
    Base.metadata.create_all(bind=engine)
include this line with main.py