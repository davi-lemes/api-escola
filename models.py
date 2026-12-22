from sqlalchemy import Column, String, Integer, ForeignKey, UniqueConstraint, Date
from sqlalchemy.orm import relationship
from database import Base

class Teacher(Base):
    __tablename__ = 'teachers'
    id = Column(
        Integer,
        primary_key=True
    )
    name = Column(
        String,
        nullable=False
    )
    subjects = relationship(
        'Subject',
        back_populates='teacher',
        passive_deletes='all'
    )


class Student(Base):
    __tablename__ = 'students'
    id = Column(
        Integer,
        primary_key=True 
    )
    name = Column(
        String,
        nullable=False
    )
    email = Column(
        String,
        nullable=False,
        unique=True
    )
    profile = relationship(
        'Profile',
        back_populates='student',
        uselist=False,
        cascade='all, delete-orphan',
        passive_deletes=True
    )
    enrollments = relationship(
        'Enrollment',
        back_populates='student',
        passive_deletes='all'
    )


class Subject(Base):
    __tablename__ = 'subjects'
    id = Column(
        Integer,
        primary_key=True
    )
    name = Column(
        String, 
        nullable=False
    )
    workload = Column(
        Integer,
    )
    teacher_id = Column(
        Integer,
        ForeignKey('teachers.id'),
        nullable=False,
        index=True
    )
    teacher = relationship(
        'Teacher',
        back_populates='subjects'
    )
    enrollments = relationship(
        'Enrollment',
        back_populates='subject',
        passive_deletes='all'
    )


class Profile(Base):
    __tablename__ = 'profiles'
    id = Column(
        Integer,
        primary_key=True
    )
    birthdate = Column(
        Date,
        nullable=False
    )
    address = Column(String)
    student_id = Column(
        Integer,
        ForeignKey('students.id', onupdate='CASCADE', ondelete='CASCADE'),
        nullable=False,
        unique=True
    )
    student = relationship(
        'Student',
        back_populates='profile'
    )


class Enrollment(Base):
    __tablename__ = 'enrollments'
    __table_args__ = (UniqueConstraint('student_id','subject_id', name='uq_enrollment_student_subject'),)
    id = Column(
        Integer,
        primary_key=True
    )
    subject_id = Column(
        Integer,
        ForeignKey('subjects.id', onupdate='CASCADE'),
        nullable=False,
        index=True
    )
    student_id = Column(
        Integer,
        ForeignKey('students.id', onupdate='CASCADE'),
        nullable=False
    )
    student = relationship(
        'Student',
        back_populates='enrollments'
    )
    subject = relationship(
        'Subject',
        back_populates='enrollments'
    )
