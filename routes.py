import csv
import io
from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from models import db, Employee, Asset, AssetAssignment, MaintenanceRecord

main_bp = Blueprint('main', __name__)

# --- Helper function for dashboard & stats ---
def get_stats():
    total = Asset.query.count()
    assigned = Asset.query.filter_by(status='Assigned').count()
    available = Asset.query.filter_by(status='Available').count()
    maintenance = Asset.query.filter_by(status='Maintenance').count()
    retired = Asset.query.filter_by(status='Retired').count()
    return {
        'total': total,
        'assigned': assigned,
        'available': available,
        'maintenance': maintenance,
        'retired': retired
    }

# --- Dashboard ---
@main_bp.route('/')
@main_bp.route('/dashboard')
def dashboard():
    stats = get_stats()
    
    # Recent assignments (latest 5)
    recent_assignments = AssetAssignment.query.order_by(AssetAssignment.id.desc()).limit(5).all()
    
    # Recent repairs (latest 5)
    recent_repairs = MaintenanceRecord.query.order_by(MaintenanceRecord.id.desc()).limit(5).all()
    
    # Category counts for chart
    categories_query = db.session.query(Asset.category, db.func.count(Asset.id)).group_by(Asset.category).all()
    categories_data = {cat: count for cat, count in categories_query}
    
    # Status counts for chart
    status_query = db.session.query(Asset.status, db.func.count(Asset.id)).group_by(Asset.status).all()
    status_data = {stat: count for stat, count in status_query}

    # Department counts for chart
    # We need to query employees assigned assets. 
    # Let's count how many assets are currently assigned per department.
    dept_query = db.session.query(Employee.department, db.func.count(Asset.id))\
        .join(AssetAssignment, Employee.id == AssetAssignment.employee_id)\
        .join(Asset, Asset.id == AssetAssignment.asset_id)\
        .filter(AssetAssignment.status == 'Active')\
        .filter(Asset.status == 'Assigned')\
        .group_by(Employee.department).all()
    dept_data = {dept: count for dept, count in dept_query}

    return render_template(
        'dashboard.html',
        stats=stats,
        recent_assignments=recent_assignments,
        recent_repairs=recent_repairs,
        categories_data=categories_data,
        status_data=status_data,
        dept_data=dept_data
    )

# --- Asset Management ---
@main_bp.route('/assets', methods=['GET', 'POST'])
def assets():
    if request.method == 'POST':
        # Add new asset
        asset_id = request.form.get('asset_id').strip().upper()
        asset_name = request.form.get('asset_name').strip()
        category = request.form.get('category')
        brand = request.form.get('brand').strip()
        model = request.form.get('model').strip()
        serial_number = request.form.get('serial_number').strip()
        purchase_date_str = request.form.get('purchase_date')
        status = request.form.get('status', 'Available')

        # Validation
        if not asset_id or not asset_name or not category or not brand or not model or not serial_number or not purchase_date_str:
            flash("All fields are required to create an asset.", "danger")
            return redirect(url_for('main.assets'))
            
        # Check if asset_id already exists
        existing = Asset.query.filter_by(asset_id=asset_id).first()
        if existing:
            flash(f"Asset ID '{asset_id}' already exists.", "danger")
            return redirect(url_for('main.assets'))

        try:
            purchase_date = datetime.strptime(purchase_date_str, '%Y-%m-%d').date()
            new_asset = Asset(
                asset_id=asset_id,
                asset_name=asset_name,
                category=category,
                brand=brand,
                model=model,
                serial_number=serial_number,
                purchase_date=purchase_date,
                status=status
            )
            db.session.add(new_asset)
            db.session.commit()
            flash(f"Asset {asset_id} added successfully!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error creating asset: {str(e)}", "danger")

        return redirect(url_for('main.assets'))

    # GET request - listing and searching assets
    search_query = request.args.get('q', '').strip()
    category_filter = request.args.get('category', '').strip()
    status_filter = request.args.get('status', '').strip()
    brand_filter = request.args.get('brand', '').strip()

    query = Asset.query

    if search_query:
        # Search by Asset ID, Asset Name, Brand, Model, Serial Number, or Employee Name
        query = query.filter(
            Asset.asset_id.like(f"%{search_query}%") |
            Asset.asset_name.like(f"%{search_query}%") |
            Asset.brand.like(f"%{search_query}%") |
            Asset.model.like(f"%{search_query}%") |
            Asset.serial_number.like(f"%{search_query}%")
        )
        
    if category_filter:
        query = query.filter(Asset.category == category_filter)
    if status_filter:
        query = query.filter(Asset.status == status_filter)
    if brand_filter:
        query = query.filter(Asset.brand == brand_filter)

    assets_list = query.order_by(Asset.asset_id.asc()).all()

    # Get categories and brands for filter options
    categories = [r[0] for r in db.session.query(Asset.category).distinct().all()]
    brands = [r[0] for r in db.session.query(Asset.brand).distinct().all()]

    # Generate next Asset ID suggestion
    max_id_asset = Asset.query.order_by(Asset.id.desc()).first()
    next_id_val = 1
    if max_id_asset and max_id_asset.asset_id.startswith('AST'):
        try:
            next_id_val = int(max_id_asset.asset_id[3:]) + 1
        except ValueError:
            pass
    next_asset_id = f"AST{next_id_val:03d}"

    return render_template(
        'assets.html',
        assets=assets_list,
        categories=categories,
        brands=brands,
        search_query=search_query,
        selected_category=category_filter,
        selected_status=status_filter,
        selected_brand=brand_filter,
        next_asset_id=next_asset_id
    )

@main_bp.route('/assets/<int:id>')
def asset_detail(id):
    asset = Asset.query.get_or_404(id)
    # Get complete assignment history (both active and returned)
    assignments = AssetAssignment.query.filter_by(asset_id=id).order_by(AssetAssignment.id.desc()).all()
    # Get active assignment if exists
    active_assignment = next((a for a in assignments if a.status == 'Active'), None)
    # Get maintenance logs
    maintenance = MaintenanceRecord.query.filter_by(asset_id=id).order_by(MaintenanceRecord.id.desc()).all()
    
    return render_template(
        'asset_detail.html',
        asset=asset,
        assignments=assignments,
        active_assignment=active_assignment,
        maintenance=maintenance
    )

@main_bp.route('/assets/<int:id>/edit', methods=['POST'])
def edit_asset(id):
    asset = Asset.query.get_or_404(id)
    
    asset.asset_name = request.form.get('asset_name').strip()
    asset.category = request.form.get('category')
    asset.brand = request.form.get('brand').strip()
    asset.model = request.form.get('model').strip()
    asset.serial_number = request.form.get('serial_number').strip()
    purchase_date_str = request.form.get('purchase_date')
    new_status = request.form.get('status')
    
    # Field check
    if not asset.asset_name or not asset.category or not asset.brand or not asset.model or not asset.serial_number or not purchase_date_str:
        flash("All fields are required.", "danger")
        return redirect(url_for('main.asset_detail', id=id))

    try:
        asset.purchase_date = datetime.strptime(purchase_date_str, '%Y-%m-%d').date()
        
        # If status is changing, make sure workflow is correct
        if asset.status != new_status:
            # If changing from Assigned to Available, terminate active assignments
            if asset.status == 'Assigned' and new_status == 'Available':
                active_assign = AssetAssignment.query.filter_by(asset_id=id, status='Active').first()
                if active_assign:
                    active_assign.status = 'Returned'
                    active_assign.return_date = date.today()
            # If status becomes Assigned, check if we assigned it (normally done via Assignment UI, but if modified here):
            # We enforce using Assignment UI for assigning, so if they manually set to Assigned, it must correspond to an active assignment.
            # Thus, we warn them or limit changing to Assigned from this edit form unless they use the Assign feature.
            if new_status == 'Assigned':
                flash("To assign this asset to an employee, please use the 'Assign' page or action button.", "warning")
                return redirect(url_for('main.asset_detail', id=id))
            
            asset.status = new_status
            
        db.session.commit()
        flash("Asset details updated successfully!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error updating asset: {str(e)}", "danger")
        
    return redirect(url_for('main.asset_detail', id=id))

@main_bp.route('/assets/<int:id>/delete', methods=['POST'])
def delete_asset(id):
    asset = Asset.query.get_or_404(id)
    # Check if there are active assignments or maintenance records that prevent deletion
    active_assign = AssetAssignment.query.filter_by(asset_id=id, status='Active').first()
    if active_assign:
        flash("Cannot delete an asset that is currently assigned. Return it first.", "danger")
        return redirect(url_for('main.asset_detail', id=id))

    try:
        # Delete associated records (cascaded automatically via SQLAlchemy or manually)
        db.session.delete(asset)
        db.session.commit()
        flash(f"Asset {asset.asset_id} deleted successfully.", "success")
        return redirect(url_for('main.assets'))
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting asset: {str(e)}", "danger")
        return redirect(url_for('main.asset_detail', id=id))

# --- Employee Management ---
@main_bp.route('/employees', methods=['GET', 'POST'])
def employees():
    if request.method == 'POST':
        # Add employee
        employee_id = request.form.get('employee_id').strip().upper()
        name = request.form.get('name').strip()
        department = request.form.get('department')
        email = request.form.get('email').strip()
        phone = request.form.get('phone').strip()

        if not employee_id or not name or not department or not email or not phone:
            flash("All fields are required to add an employee.", "danger")
            return redirect(url_for('main.employees'))

        # Check unique employee_id
        existing = Employee.query.filter_by(employee_id=employee_id).first()
        if existing:
            flash(f"Employee ID '{employee_id}' already exists.", "danger")
            return redirect(url_for('main.employees'))

        try:
            new_emp = Employee(
                employee_id=employee_id,
                name=name,
                department=department,
                email=email,
                phone=phone
            )
            db.session.add(new_emp)
            db.session.commit()
            flash(f"Employee {name} added successfully!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error adding employee: {str(e)}", "danger")
            
        return redirect(url_for('main.employees'))

    employees_list = Employee.query.order_by(Employee.employee_id.asc()).all()
    
    # Generate next Employee ID suggestion
    max_emp = Employee.query.order_by(Employee.id.desc()).first()
    next_id_val = 1
    if max_emp and max_emp.employee_id.startswith('EMP'):
        try:
            next_id_val = int(max_emp.employee_id[3:]) + 1
        except ValueError:
            pass
    next_employee_id = f"EMP{next_id_val:03d}"

    return render_template(
        'employees.html',
        employees=employees_list,
        next_employee_id=next_employee_id
    )

@main_bp.route('/employees/<int:id>')
def employee_detail(id):
    employee = Employee.query.get_or_404(id)
    # Get assignments
    assignments = AssetAssignment.query.filter_by(employee_id=id).order_by(AssetAssignment.id.desc()).all()
    # Separate active and history
    active_assignments = [a for a in assignments if a.status == 'Active']
    history_assignments = [a for a in assignments if a.status == 'Returned']
    
    return render_template(
        'employee_detail.html',
        employee=employee,
        active_assignments=active_assignments,
        history_assignments=history_assignments
    )

@main_bp.route('/employees/<int:id>/edit', methods=['POST'])
def edit_employee(id):
    employee = Employee.query.get_or_404(id)
    
    employee.name = request.form.get('name').strip()
    employee.department = request.form.get('department')
    employee.email = request.form.get('email').strip()
    employee.phone = request.form.get('phone').strip()
    
    if not employee.name or not employee.department or not employee.email or not employee.phone:
        flash("All fields are required.", "danger")
        return redirect(url_for('main.employee_detail', id=id))

    try:
        db.session.commit()
        flash("Employee profile updated successfully!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error updating profile: {str(e)}", "danger")
        
    return redirect(url_for('main.employee_detail', id=id))

@main_bp.route('/employees/<int:id>/delete', methods=['POST'])
def delete_employee(id):
    employee = Employee.query.get_or_404(id)
    # Check if there are active assignments
    active_assign = AssetAssignment.query.filter_by(employee_id=id, status='Active').first()
    if active_assign:
        flash("Cannot delete an employee who currently holds active assets. Return all assets first.", "danger")
        return redirect(url_for('main.employee_detail', id=id))

    try:
        db.session.delete(employee)
        db.session.commit()
        flash(f"Employee {employee.name} deleted successfully.", "success")
        return redirect(url_for('main.employees'))
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting employee: {str(e)}", "danger")
        return redirect(url_for('main.employee_detail', id=id))

# --- Asset Assignment (Checkout / Checkin) ---
@main_bp.route('/assignments', methods=['GET', 'POST'])
def assignments():
    if request.method == 'POST':
        asset_id_str = request.form.get('asset_id')
        employee_id_str = request.form.get('employee_id')
        assigned_date_str = request.form.get('assigned_date')

        if not asset_id_str or not employee_id_str or not assigned_date_str:
            flash("All fields are required to assign an asset.", "danger")
            return redirect(url_for('main.assignments'))

        try:
            asset_db_id = int(asset_id_str)
            employee_db_id = int(employee_id_str)
            assigned_date = datetime.strptime(assigned_date_str, '%Y-%m-%d').date()

            asset = Asset.query.get(asset_db_id)
            employee = Employee.query.get(employee_db_id)

            if not asset:
                flash("Selected asset does not exist.", "danger")
                return redirect(url_for('main.assignments'))
            if not employee:
                flash("Selected employee does not exist.", "danger")
                return redirect(url_for('main.assignments'))
            if asset.status != 'Available':
                flash(f"Asset '{asset.asset_id}' is not available (Current Status: {asset.status}).", "danger")
                return redirect(url_for('main.assignments'))

            # Check if employee has this asset assigned already
            existing_active = AssetAssignment.query.filter_by(asset_id=asset_db_id, employee_id=employee_db_id, status='Active').first()
            if existing_active:
                flash("This asset is already assigned to this employee.", "warning")
                return redirect(url_for('main.assignments'))

            # Create assignment
            new_assign = AssetAssignment(
                asset_id=asset_db_id,
                employee_id=employee_db_id,
                assigned_date=assigned_date,
                status='Active'
            )
            asset.status = 'Assigned'
            
            db.session.add(new_assign)
            db.session.commit()
            
            flash(f"Asset {asset.asset_id} successfully assigned to {employee.name}!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error during assignment: {str(e)}", "danger")

        return redirect(url_for('main.assignments'))

    # GET request - load assignment interface
    active_assignments = AssetAssignment.query.filter_by(status='Active').order_by(AssetAssignment.id.desc()).all()
    available_assets = Asset.query.filter_by(status='Available').order_by(Asset.asset_id.asc()).all()
    employees_list = Employee.query.order_by(Employee.name.asc()).all()
    today_date = date.today().strftime('%Y-%m-%d')

    return render_template(
        'assignments.html',
        active_assignments=active_assignments,
        available_assets=available_assets,
        employees=employees_list,
        today_date=today_date
    )

@main_bp.route('/assignments/<int:id>/return', methods=['POST'])
def return_asset(id):
    assignment = AssetAssignment.query.get_or_404(id)
    return_date_str = request.form.get('return_date')
    
    if not return_date_str:
        return_date = date.today()
    else:
        try:
            return_date = datetime.strptime(return_date_str, '%Y-%m-%d').date()
        except ValueError:
            return_date = date.today()

    if return_date < assignment.assigned_date:
        flash("Return date cannot be earlier than the assignment date.", "danger")
        return redirect(request.referrer or url_for('main.assignments'))

    try:
        assignment.return_date = return_date
        assignment.status = 'Returned'
        
        # Mark asset as Available again
        asset = Asset.query.get(assignment.asset_id)
        if asset:
            asset.status = 'Available'
            
        db.session.commit()
        flash(f"Asset {asset.asset_id} returned successfully!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error returning asset: {str(e)}", "danger")

    return redirect(request.referrer or url_for('main.assignments'))

# --- Reports & Charts ---
@main_bp.route('/reports')
def reports():
    stats = get_stats()
    
    # Department breakdown
    dept_query = db.session.query(Employee.department, db.func.count(Asset.id))\
        .join(AssetAssignment, Employee.id == AssetAssignment.employee_id)\
        .join(Asset, Asset.id == AssetAssignment.asset_id)\
        .filter(AssetAssignment.status == 'Active')\
        .filter(Asset.status == 'Assigned')\
        .group_by(Employee.department).all()
    dept_data = {dept: count for dept, count in dept_query}

    # Categories breakdown
    categories_query = db.session.query(Asset.category, db.func.count(Asset.id)).group_by(Asset.category).all()
    categories_data = {cat: count for cat, count in categories_query}

    # List of assets for report preview
    assets_all = Asset.query.order_by(Asset.asset_id.asc()).all()

    # Calculate utilization
    assigned_count = stats['assigned']
    total_count = stats['total']
    utilization_rate = round((assigned_count / total_count * 100), 2) if total_count > 0 else 0

    return render_template(
        'reports.html',
        stats=stats,
        dept_data=dept_data,
        categories_data=categories_data,
        assets=assets_all,
        utilization_rate=utilization_rate
    )

@main_bp.route('/reports/export')
def export_csv():
    # Generate CSV of entire inventory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        'Asset ID', 'Asset Name', 'Category', 'Brand', 'Model', 
        'Serial Number', 'Purchase Date', 'Status', 'Current Assignee', 'Department'
    ])
    
    # Query all assets and join with active assignments to find current holder
    assets_all = Asset.query.order_by(Asset.asset_id.asc()).all()
    
    for a in assets_all:
        curr_assignee = "N/A"
        curr_dept = "N/A"
        if a.status == 'Assigned':
            active_assign = AssetAssignment.query.filter_by(asset_id=a.id, status='Active').first()
            if active_assign and active_assign.employee:
                curr_assignee = active_assign.employee.name
                curr_dept = active_assign.employee.department
                
        writer.writerow([
            a.asset_id,
            a.asset_name,
            a.category,
            a.brand,
            a.model,
            a.serial_number,
            a.purchase_date.strftime('%Y-%m-%d') if a.purchase_date else '',
            a.status,
            curr_assignee,
            curr_dept
        ])
        
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=it_asset_inventory_report.csv"}
    )

# --- Maintenance Module ---
@main_bp.route('/maintenance', methods=['GET', 'POST'])
def maintenance():
    if request.method == 'POST':
        asset_id_str = request.form.get('asset_id')
        repair_date_str = request.form.get('repair_date')
        issue_description = request.form.get('issue_description').strip()
        vendor = request.form.get('vendor').strip()
        cost_str = request.form.get('cost').strip()

        if not asset_id_str or not repair_date_str or not issue_description or not vendor or not cost_str:
            flash("All fields are required to log maintenance.", "danger")
            return redirect(url_for('main.maintenance'))

        try:
            asset_db_id = int(asset_id_str)
            repair_date = datetime.strptime(repair_date_str, '%Y-%m-%d').date()
            cost = float(cost_str)

            asset = Asset.query.get(asset_db_id)
            if not asset:
                flash("Selected asset does not exist.", "danger")
                return redirect(url_for('main.maintenance'))
                
            # If asset is currently assigned, make sure it is returned first
            active_assign = AssetAssignment.query.filter_by(asset_id=asset.id, status='Active').first()
            if active_assign:
                # Automate returning it first
                active_assign.status = 'Returned'
                active_assign.return_date = repair_date
                
            # Create maintenance record
            new_record = MaintenanceRecord(
                asset_id=asset_db_id,
                repair_date=repair_date,
                issue_description=issue_description,
                vendor=vendor,
                cost=cost,
                status='Under Repair'
            )
            asset.status = 'Maintenance'
            
            db.session.add(new_record)
            db.session.commit()
            
            flash(f"Asset {asset.asset_id} sent to maintenance & status updated.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error logging maintenance: {str(e)}", "danger")

        return redirect(url_for('main.maintenance'))

    # GET request
    under_repair = MaintenanceRecord.query.filter_by(status='Under Repair').order_by(MaintenanceRecord.repair_date.desc()).all()
    completed_repairs = MaintenanceRecord.query.filter_by(status='Completed').order_by(MaintenanceRecord.repair_date.desc()).all()
    
    # We can send any asset NOT currently in Retired or Maintenance to repair
    sendable_assets = Asset.query.filter(Asset.status.in_(['Available', 'Assigned'])).order_by(Asset.asset_id.asc()).all()
    
    # Total maintenance cost metric
    total_cost = db.session.query(db.func.sum(MaintenanceRecord.cost)).scalar() or 0.0
    total_cost = round(total_cost, 2)
    
    today_date = date.today().strftime('%Y-%m-%d')

    return render_template(
        'maintenance.html',
        under_repair=under_repair,
        completed_repairs=completed_repairs,
        sendable_assets=sendable_assets,
        total_cost=total_cost,
        today_date=today_date
    )

@main_bp.route('/maintenance/<int:id>/complete', methods=['POST'])
def complete_maintenance(id):
    record = MaintenanceRecord.query.get_or_404(id)
    
    try:
        record.status = 'Completed'
        
        # Mark asset as Available again
        asset = Asset.query.get(record.asset_id)
        if asset:
            asset.status = 'Available'
            
        db.session.commit()
        flash(f"Maintenance completed for asset {asset.asset_id}. Device is now Available.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error completing maintenance: {str(e)}", "danger")
        
    return redirect(url_for('main.maintenance'))
