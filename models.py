from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Employee(db.Model):
    __tablename__ = 'employees'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    assignments = db.relationship('AssetAssignment', back_populates='employee', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'name': self.name,
            'department': self.department,
            'email': self.email,
            'phone': self.phone,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class Asset(db.Model):
    __tablename__ = 'assets'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    asset_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Laptop, Monitor, Printer, Router, Switch, Mobile Device
    brand = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    serial_number = db.Column(db.String(100), nullable=False)
    purchase_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Available', nullable=False)  # Available, Assigned, Maintenance, Retired
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    assignments = db.relationship('AssetAssignment', back_populates='asset', lazy=True, cascade='all, delete-orphan')
    maintenance_records = db.relationship('MaintenanceRecord', back_populates='asset', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'asset_id': self.asset_id,
            'asset_name': self.asset_name,
            'category': self.category,
            'brand': self.brand,
            'model': self.model,
            'serial_number': self.serial_number,
            'purchase_date': self.purchase_date.strftime('%Y-%m-%d') if self.purchase_date else None,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class AssetAssignment(db.Model):
    __tablename__ = 'asset_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    assigned_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Active', nullable=False)  # Active, Returned

    # Relationships
    asset = db.relationship('Asset', back_populates='assignments')
    employee = db.relationship('Employee', back_populates='assignments')

    def to_dict(self):
        return {
            'id': self.id,
            'asset_id': self.asset_id,
            'employee_id': self.employee_id,
            'assigned_date': self.assigned_date.strftime('%Y-%m-%d') if self.assigned_date else None,
            'return_date': self.return_date.strftime('%Y-%m-%d') if self.return_date else None,
            'status': self.status
        }


class MaintenanceRecord(db.Model):
    __tablename__ = 'maintenance_records'
    
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'), nullable=False)
    repair_date = db.Column(db.Date, nullable=False)
    issue_description = db.Column(db.Text, nullable=False)
    vendor = db.Column(db.String(100), nullable=False)
    cost = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Under Repair', nullable=False)  # Under Repair, Completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    asset = db.relationship('Asset', back_populates='maintenance_records')

    def to_dict(self):
        return {
            'id': self.id,
            'asset_id': self.asset_id,
            'repair_date': self.repair_date.strftime('%Y-%m-%d') if self.repair_date else None,
            'issue_description': self.issue_description,
            'vendor': self.vendor,
            'cost': self.cost,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
