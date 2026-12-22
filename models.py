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
    school_classes = relationship(
        'SchoolClass',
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
        nullable=False,
        unique=True
    )
    workload = Column(Integer)
    school_classes = relationship(
        'SchoolClass',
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
    __table_args__ = (UniqueConstraint('student_id','class_id', name='uq_enrollment_student_class'),)
    id = Column(
        Integer,
        primary_key=True
    )
    class_id = Column(
        Integer,
        ForeignKey('classes.id', onupdate='CASCADE'),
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
    school_class = relationship(
        'SchoolClass',
        back_populates='enrollments'
    )

class SchoolClass(Base):
    __tablename__ = 'classes'
    __table_args__ = (UniqueConstraint('subject_id', 'teacher_id', 'semester', name='uq_class_subject_teacher_semester'),)
    id = Column(
        Integer,
        primary_key=True
    )
    subject_id = Column(
        Integer,
        ForeignKey('subjects.id', onupdate='CASCADE'),
        nullable=False
    )
    teacher_id = Column(
        Integer,
        ForeignKey('teachers.id'),
        nullable=False,
        index=True
    )
    semester = Column(
        String,
        nullable=False
    )
    subject = relationship(
        'Subject',
        back_populates='school_classes'
    )
    teacher = relationship(
        'Teacher',
        back_populates='school_classes'
    )
    enrollments = relationship(
        'Enrollment',
        back_populates='school_class',
        passive_deletes='all'
    )
