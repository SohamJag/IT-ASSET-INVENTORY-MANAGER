# IT Asset Inventory Manager

A premium Flask-based IT Asset Inventory Manager designed for IT administrators to monitor and track hardware distributions, employee devices, repair cycles, and inventory analytics metrics. Styled with a striking crimson-red dark mode theme.

## Visual Walkthrough

Here is the interface of the IT Asset Inventory Manager:

### 1. Dashboard
Displays key inventory metrics, recent activity logs, and real-time Chart.js status and category distributions.
![Dashboard](screenshots/dashboard.png)

### 2. Asset Management & Filters
Search and filter inventory assets by keyword, category, status, or brand.
![Assets List](screenshots/assets_search.png)

### 3. Asset Details & Dynamic QR Scanner
Review full specifications, dynamic QR canvas label generated in-browser, assignment histories, and maintenance records.
![Asset Detail](screenshots/asset_detail.png)

### 4. Employee Directory
Card grid showcasing staff contact details and current active device counts.
![Employees](screenshots/employees.png)

### 5. Employee Profile Details
Detailed page showing employee specifications, currently assigned devices, and historical returned items.
![Employee Detail](screenshots/employee_detail.png)

### 6. Asset Assignments Console
Checkout panel with request parameter pre-selections and tables listing all active deployments.
![Assignments](screenshots/assignments.png)

### 7. Maintenance Tracking
Submit items to the repair shop, record vendor/cost parameters, trace total repair expenses, and resolve active repairs.
![Maintenance](screenshots/maintenance.png)

### 8. Analytics & CSV Export Reports
Horizontal bar charts showing department allocations, utilization rate dials, and one-click download for the complete inventory CSV dataset.
![Reports](screenshots/reports.png)

---

## Features

- **Dynamic Crimson Dashboard**: Glow-highlight counters for inventory states (Total, Assigned, Available, Maintenance, Retired) and double Chart.js visualizations.
- **Asset Lifecycle Management**: Add, view specs, edit, delete, and filter assets by brand, category, and status.
- **Dynamic QR Code Generation**: In-browser client-side QRious generation rendering immediate scanner tags for every asset.
- **Employee Directory**: Profile tracking, active device counts, historical allocation charts, and contact specs.
- **Assignment System (Checkout/Checkin)**: Check out items to employees, review active list, and complete checkout returns. Supports cross-page parameter pre-selection.
- **Maintenance Tracking**: Send items to maintenance, record vendors and service charges, track overall repair expenses, and resolve/return items to available pool.
- **Advanced Reports**: Cumulative statistics, Horizontal department allocation graphs, and one-click download for the complete inventory CSV dataset.
- **Automated DB Seeding**: Self-populates 50 employees, 100 assets across 6 categories (Laptops, Monitors, Printers, Routers, Switches, Mobile Devices), active checkouts, completed return histories, and active/closed repairs.

## Schema Architecture (SQLite)

- **employees**: `id`, `employee_id`, `name`, `department`, `email`, `phone`, `created_at`
- **assets**: `id`, `asset_id`, `asset_name`, `category`, `brand`, `model`, `serial_number`, `purchase_date`, `status`, `created_at`
- **asset_assignments**: `id`, `asset_id`, `employee_id`, `assigned_date`, `return_date`, `status`
- **maintenance_records**: `id`, `asset_id`, `repair_date`, `issue_description`, `vendor`, `cost`, `status`, `created_at`

## Quick Start Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python app.py
   ```

3. Open your browser and navigate to:
   ```
   http://127.0.0.1:5001/
   ```

*(Note: The database auto-seeds on first launch if `inventory.db` is empty or missing)*

## Contributors

- **Soham Jagtap** (Sole Contributor)
