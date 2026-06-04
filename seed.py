import random
from datetime import datetime, date, timedelta
from models import db, Employee, Asset, AssetAssignment, MaintenanceRecord

def seed_data():
    # 1. Departments
    departments = ['IT Department', 'HR Department', 'Finance Department', 'Engineering', 'Sales', 'Marketing', 'Operations']
    
    # 2. Generate 50 Employees
    first_names = [
        'Soham', 'Sarah', 'John', 'Emily', 'Michael', 'Jessica', 'David', 'Ashley', 'James', 'Amanda',
        'Robert', 'Megan', 'William', 'Katelyn', 'Joseph', 'Rachel', 'Daniel', 'Stephanie', 'Charles', 'Elizabeth',
        'Matthew', 'Nicole', 'Christopher', 'Samantha', 'Andrew', 'Lauren', 'Richard', 'Amber', 'Thomas', 'Kayla',
        'Daniel', 'Brittany', 'Paul', 'Taylor', 'Mark', 'Kimberly', 'Donald', 'Heather', 'George', 'Melissa',
        'Kenneth', 'Tiffany', 'Steven', 'Chelsea', 'Edward', 'Brianna', 'Ronald', 'Katherine', 'Timothy', 'Alexandra'
    ]
    last_names = [
        'Jagtap', 'Smith', 'Doe', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
        'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore',
        'Jackson', 'Martin', 'Lee', 'Perez', 'Thompson', 'White', 'Harris', 'Sanchez', 'Clark', 'Ramirez',
        'Lewis', 'Robinson', 'Walker', 'Young', 'Allen', 'King', 'Wright', 'Scott', 'Torres', 'Nguyen',
        'Hill', 'Flores', 'Green', 'Adams', 'Nelson', 'Baker', 'Hall', 'Rivera', 'Campbell', 'Mitchell'
    ]
    
    employees = []
    # Guarantee Soham Jagtap, Sarah, John exist as per example
    employee_specs = [
        ('Soham Jagtap', 'IT Department', 'soham.jagtap@company.com', '+1-555-0101'),
        ('Sarah Connor', 'HR Department', 'sarah.connor@company.com', '+1-555-0102'),
        ('John Doe', 'Finance Department', 'john.doe@company.com', '+1-555-0103'),
    ]
    
    for i, spec in enumerate(employee_specs):
        emp_id = f"EMP{i+1:03d}"
        name, dept, email, phone = spec
        emp = Employee(
            employee_id=emp_id,
            name=name,
            department=dept,
            email=email,
            phone=phone,
            created_at=datetime.now() - timedelta(days=random.randint(60, 200))
        )
        employees.append(emp)
        db.session.add(emp)
        
    used_names = {spec[0] for spec in employee_specs}
    
    while len(employees) < 50:
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        full_name = f"{fn} {ln}"
        if full_name in used_names:
            continue
        used_names.add(full_name)
        
        emp_id = f"EMP{len(employees)+1:03d}"
        dept = random.choice(departments)
        email = f"{fn.lower()}.{ln.lower()}@company.com"
        phone = f"+1-555-01{len(employees)+3:02d}"
        
        emp = Employee(
            employee_id=emp_id,
            name=full_name,
            department=dept,
            email=email,
            phone=phone,
            created_at=datetime.now() - timedelta(days=random.randint(30, 180))
        )
        employees.append(emp)
        db.session.add(emp)
        
    db.session.commit()
    
    # 3. Generate 100 Assets
    # Categories: 40 Laptops, 20 Monitors, 15 Printers, 10 Routers, 10 Switches, 5 Mobile Devices
    assets = []
    
    # Laptop spec generators (40)
    laptop_brands = [
        ('Dell', 'Latitude 5440', 'Dell Latitude 5440'),
        ('Dell', 'XPS 15', 'Dell XPS 15 High-Performance'),
        ('Apple', 'MacBook Pro 14', 'Apple MacBook Pro 14" M3'),
        ('Apple', 'MacBook Air 13', 'Apple MacBook Air 13" M2'),
        ('Lenovo', 'ThinkPad T14', 'Lenovo ThinkPad T14 Gen 4'),
        ('Lenovo', 'ThinkPad X1 Carbon', 'Lenovo ThinkPad X1 Carbon Gen 11'),
        ('HP', 'EliteBook 840', 'HP EliteBook 840 G10')
    ]
    
    # Monitor spec generators (20)
    monitor_brands = [
        ('Dell', 'UltraSharp U2723QE', 'Dell UltraSharp 27" 4K Monitor'),
        ('LG', 'UltraFine 27UN880', 'LG UltraFine 27" Ergo Monitor'),
        ('Samsung', 'Odyssey G5', 'Samsung Odyssey 32" Curved Monitor'),
        ('HP', 'E24 G4', 'HP E24 G4 FHD Monitor')
    ]
    
    # Printer spec generators (15)
    printer_brands = [
        ('HP', 'LaserJet Pro M404dn', 'HP LaserJet Pro Mono Printer'),
        ('Brother', 'MFC-L2710DW', 'Brother Multi-Function Laser Printer'),
        ('Canon', 'imageCLASS LBP6230dw', 'Canon imageCLASS Compact Printer'),
        ('Epson', 'EcoTank ET-3850', 'Epson EcoTank Supertank Printer')
    ]
    
    # Router spec generators (10)
    router_brands = [
        ('Cisco', 'ISR 1100', 'Cisco ISR 1100 Enterprise Router'),
        ('Ubiquiti', 'EdgeRouter 4', 'Ubiquiti EdgeRouter 4-Port'),
        ('Netgear', 'Nighthawk RAX50', 'Netgear Nighthawk WiFi 6 Router'),
        ('TP-Link', 'Archer AX55', 'TP-Link Archer AX55 Smart Router')
    ]
    
    # Switch spec generators (10)
    switch_brands = [
        ('Cisco', 'Catalyst 9200L', 'Cisco Catalyst 24-Port Switch'),
        ('Ubiquiti', 'UniFi Switch 24', 'Ubiquiti UniFi 24-Port Managed Switch'),
        ('Netgear', 'ProSAFE GS108', 'Netgear ProSAFE 8-Port Gigabit Switch'),
        ('TP-Link', 'JetStream TL-SG3428', 'TP-Link JetStream 24-Port Managed Switch')
    ]
    
    # Mobile Device spec generators (5)
    mobile_brands = [
        ('Apple', 'iPhone 15 Pro', 'Apple iPhone 15 Pro 128GB'),
        ('Apple', 'iPhone 14', 'Apple iPhone 14 128GB'),
        ('Samsung', 'Galaxy S24', 'Samsung Galaxy S24 5G'),
        ('Samsung', 'Galaxy A54', 'Samsung Galaxy A54 5G'),
        ('Google', 'Pixel 8', 'Google Pixel 8 128GB')
    ]
    
    # helper to generate random serial
    def gen_serial(category):
        prefix = category[:3].upper()
        digits = "".join(str(random.randint(0, 9)) for _ in range(8))
        return f"{prefix}{digits}"
        
    asset_index = 1
    
    # We need to distribute statuses:
    # Target: 65 Assigned, 25 Available, 8 Maintenance, 2 Retired
    # Let's assign these statuses to our assets as we generate them.
    # Total count = 40 + 20 + 15 + 10 + 10 + 5 = 100.
    # Let's shuffle a list of statuses to apply to the assets:
    statuses = (
        ['Assigned'] * 65 +
        ['Available'] * 25 +
        ['Maintenance'] * 8 +
        ['Retired'] * 2
    )
    # Shuffle statuses so categories are randomly distributed among statuses
    random.shuffle(statuses)
    
    categories_data = [
        ('Laptop', 40, laptop_brands),
        ('Monitor', 20, monitor_brands),
        ('Printer', 15, printer_brands),
        ('Router', 10, router_brands),
        ('Switch', 10, switch_brands),
        ('Mobile Device', 5, mobile_brands)
    ]
    
    status_pointer = 0
    for cat_name, count, brand_list in categories_data:
        for _ in range(count):
            brand, model, name = random.choice(brand_list)
            # Create a little variety in name
            specific_name = f"{name} #{100 + asset_index}"
            
            asset_status = statuses[status_pointer]
            status_pointer += 1
            
            # Purchase date between 2 years ago and 10 days ago
            days_ago = random.randint(10, 730)
            purchase_date = date.today() - timedelta(days=days_ago)
            
            asset_id = f"AST{asset_index:03d}"
            
            asset = Asset(
                asset_id=asset_id,
                asset_name=specific_name,
                category=cat_name,
                brand=brand,
                model=model,
                serial_number=gen_serial(cat_name),
                purchase_date=purchase_date,
                status=asset_status,
                created_at=datetime.now() - timedelta(days=days_ago)
            )
            assets.append(asset)
            db.session.add(asset)
            asset_index += 1
            
    db.session.commit()
    
    # 4. Create assignments, returns, and maintenance records
    # Let's align assignments with assets having 'Assigned' status.
    assigned_assets = [a for a in assets if a.status == 'Assigned']
    available_assets = [a for a in assets if a.status == 'Available']
    maintenance_assets = [a for a in assets if a.status == 'Maintenance']
    retired_assets = [a for a in assets if a.status == 'Retired']
    
    # Let's ensure the example assignments are respected:
    # 1. Laptop AST001 assigned to Soham Jagtap (EMP001)
    # 2. Monitor AST041 assigned to Sarah Connor (EMP002) - Wait, let's explicitly find/set these
    ast001 = next((a for a in assets if a.asset_id == 'AST001'), None)
    emp001 = next((e for e in employees if e.employee_id == 'EMP001'), None)
    ast041 = next((a for a in assets if a.asset_id == 'AST041'), None)
    emp002 = next((e for e in employees if e.employee_id == 'EMP002'), None)
    
    # Let's manually handle AST001 -> EMP001
    if ast001 and emp001:
        ast001.status = 'Assigned'
        # Remove from assigned_assets if it was there, to avoid double assigning
        if ast001 in assigned_assets:
            assigned_assets.remove(ast001)
        # Create assignment
        assign_date = ast001.purchase_date + timedelta(days=2)
        assign = AssetAssignment(
            asset_id=ast001.id,
            employee_id=emp001.id,
            assigned_date=assign_date,
            status='Active'
        )
        db.session.add(assign)
        
    # Let's manually handle AST041 -> EMP002
    if ast041 and emp002:
        ast041.status = 'Assigned'
        if ast041 in assigned_assets:
            assigned_assets.remove(ast041)
        assign_date = ast041.purchase_date + timedelta(days=2)
        assign = AssetAssignment(
            asset_id=ast041.id,
            employee_id=emp002.id,
            assigned_date=assign_date,
            status='Active'
        )
        db.session.add(assign)
        
    # Now assign the rest of the 'assigned_assets' (which are currently marked status='Assigned')
    # to random employees.
    for asset in assigned_assets:
        emp = random.choice(employees)
        # assign date between purchase_date and today - 5 days
        max_days = (date.today() - asset.purchase_date).days
        days_offset = random.randint(1, max(1, max_days - 2))
        assign_date = asset.purchase_date + timedelta(days=days_offset)
        
        assign = AssetAssignment(
            asset_id=asset.id,
            employee_id=emp.id,
            assigned_date=assign_date,
            status='Active'
        )
        db.session.add(assign)
        
    # Let's create some HISTORICAL (Returned) assignments to show history
    # We will pick 20 assets (can be currently Assigned or Available) and add completed past assignments.
    history_assets = random.sample(assets, 20)
    for asset in history_assets:
        # We need the employee to be someone else
        emp = random.choice(employees)
        # Purchase date to assigned date
        max_days = (date.today() - asset.purchase_date).days
        if max_days > 15:
            offset_start = random.randint(1, max_days - 14)
            offset_end = offset_start + random.randint(5, 10)
            
            assign_date = asset.purchase_date + timedelta(days=offset_start)
            return_date = asset.purchase_date + timedelta(days=offset_end)
            
            past_assign = AssetAssignment(
                asset_id=asset.id,
                employee_id=emp.id,
                assigned_date=assign_date,
                return_date=return_date,
                status='Returned'
            )
            db.session.add(past_assign)
            
    # For retired assets:
    # Add a returned assignment, then mark as retired
    for asset in retired_assets:
        emp = random.choice(employees)
        max_days = (date.today() - asset.purchase_date).days
        if max_days > 10:
            offset_start = random.randint(1, max_days - 8)
            offset_end = offset_start + random.randint(5, 8)
            
            past_assign = AssetAssignment(
                asset_id=asset.id,
                employee_id=emp.id,
                assigned_date=asset.purchase_date + timedelta(days=offset_start),
                return_date=asset.purchase_date + timedelta(days=offset_end),
                status='Returned'
            )
            db.session.add(past_assign)
            
    # For maintenance assets:
    # Put them in maintenance records.
    # 8 assets in maintenance
    maintenance_issues = [
        'Screen replacement needed',
        'Battery draining very quickly',
        'Keyboard keys unresponsive',
        'Overheating under load',
        'Fuser unit jammed',
        'Will not power on',
        'OS corrupt / boot loop',
        'Port damage on port 3'
    ]
    vendors = ['Dell Service Center', 'Apple Care', 'HP Authorized Partner', 'Local IT Services', 'Cisco Support']
    
    for idx, asset in enumerate(maintenance_assets):
        # We also might want a past returned assignment if it was assigned before going to maintenance
        emp = random.choice(employees)
        past_assign = AssetAssignment(
            asset_id=asset.id,
            employee_id=emp.id,
            assigned_date=asset.purchase_date + timedelta(days=1),
            return_date=date.today() - timedelta(days=random.randint(1, 5)),
            status='Returned'
        )
        db.session.add(past_assign)
        
        # Add maintenance record
        repair_date = date.today() - timedelta(days=random.randint(0, 4))
        m_rec = MaintenanceRecord(
            asset_id=asset.id,
            repair_date=repair_date,
            issue_description=maintenance_issues[idx % len(maintenance_issues)],
            vendor=random.choice(vendors),
            cost=round(random.uniform(50.0, 350.0), 2),
            status='Under Repair'
        )
        db.session.add(m_rec)
        
    # Also add some COMPLETED maintenance records to show repair history
    # Let's take 10 random assets and give them a completed maintenance record.
    completed_maintenance_assets = random.sample(assets, 10)
    for asset in completed_maintenance_assets:
        days_ago = random.randint(15, 60)
        repair_date = date.today() - timedelta(days=days_ago)
        m_rec = MaintenanceRecord(
            asset_id=asset.id,
            repair_date=repair_date,
            issue_description='Routine checkup & firmware update',
            vendor=random.choice(vendors),
            cost=round(random.uniform(30.0, 100.0), 2),
            status='Completed'
        )
        db.session.add(m_rec)
        
    db.session.commit()
    print("Database seeding completed successfully!")
