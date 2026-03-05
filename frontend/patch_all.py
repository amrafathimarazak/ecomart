import re
import os
import shutil

base_dir = r'c:\Users\HP\ecomart\backend'

# 1. Patch app.py
app_py = os.path.join(base_dir, 'app.py')
with open(app_py, 'r', encoding='utf-8') as f:
    content = f.read()

staff_sales_code = """
@app.route('/staff/sales')
@role_required('staff')
def staff_sales():
    return render_template('staff/sales.html')
"""
if 'def staff_sales():' not in content:
    content = content.replace(
        "@app.route('/admin/sales')\n@role_required('admin')\ndef admin_sales():\n    return render_template('admin/sales.html')",
        "@app.route('/admin/sales')\n@role_required('admin')\ndef admin_sales():\n    return render_template('admin/sales.html')\n" + staff_sales_code
    )

api_regex = r"@app\.route\('/api/admin/sales', methods=\['GET'\]\).*?def get_admin_sales\(\):.*?(?=@app\.route|# ==|\Z)"
match = re.search(api_regex, content, re.DOTALL)
if match and 'def get_staff_sales():' not in content:
    api_code = match.group(0)
    staff_api_code = api_code.replace("'/api/admin/sales'", "'/api/staff/sales'").replace("@role_required('admin')", "@role_required('staff')").replace('def get_admin_sales():', 'def get_staff_sales():')
    content = content.replace(api_code, api_code + '\n' + staff_api_code)

with open(app_py, 'w', encoding='utf-8') as f:
    f.write(content)


# 2. Duplicate admin/sales.html to staff/sales.html
admin_sales_html = os.path.join(base_dir, 'templates', 'admin', 'sales.html')
staff_sales_html = os.path.join(base_dir, 'templates', 'staff', 'sales.html')
dashboard_staff = os.path.join(base_dir, 'templates', 'staff', 'dashboard.html')

if os.path.exists(admin_sales_html):
    shutil.copy(admin_sales_html, staff_sales_html)
    
    with open(staff_sales_html, 'r', encoding='utf-8') as f:
        html = f.read()

    # Change to STAFF title
    html = html.replace('ECOMART <span style="font-weight:300; font-size:0.8em; opacity:0.7; margin-left:5px">ADMIN</span>',
                        'ECOMART <span style="font-weight:300; font-size:0.8em; opacity:0.7; margin-left:5px">STAFF</span>')
    html = html.replace('ECOMART Admin', 'ECOMART Staff')
    
    # Change Back to Staff Dashboard
    html = re.sub(r'href="\{\{\s*url_for\(\'admin_dashboard\'\)\s*\}\}"[^>]*>&larr; Back to Dashboard</a>',
                  r'href="{{ url_for(\'staff_dashboard\') }}" style="color: #666; text-decoration: none; font-size: 0.9em;">&larr; Back to Dashboard</a>', html)

    # Change fetch route
    html = html.replace("fetch(`/api/admin/sales?", "fetch(`/api/staff/sales?")

    # Grab the Staff Sidebar exactly as it is in staff/dashboard.html
    with open(dashboard_staff, 'r', encoding='utf-8') as f2:
        staff_dash_html = f2.read()
    staff_side_match = re.search(r'<aside class="sidebar">.*?</aside>', staff_dash_html, re.DOTALL)
    if staff_side_match:
        html = re.sub(r'<aside class="sidebar">.*?</aside>', staff_side_match.group(0), html, flags=re.DOTALL)

    with open(staff_sales_html, 'w', encoding='utf-8') as f:
        f.write(html)


# 3. Patch Sidebars
# We will insert Sales and Vendors for admin sidebars
admin_insert = """
                <li><a href="{{ url_for('admin_sales') }}">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="12" y1="1" x2="12" y2="23" />
                            <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
                        </svg>
                        Sales
                    </a></li>
                <li><a href="{{ url_for('admin_vendors') }}">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M3 21h18" />
                            <path d="M5 21V7l8-4 8 4v14" />
                            <path d="M17 21v-8H7v8" />
                        </svg>
                        Vendors
                    </a></li>
"""
admin_target = r"(\s+<li><a href=\"\{\{\s*url_for\('admin_feedbacks'\)\s*\}\}\".*?Feedbacks\s*</a></li>)"

staff_insert = """
                <li><a href="{{ url_for('staff_sales') }}">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="12" y1="1" x2="12" y2="23" />
                            <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
                        </svg>
                        Sales
                    </a></li>
"""
staff_target = r"(\s+<li><a href=\"(?:\{\{\s*url_for\('logout'\)\s*\}\}|\/logout)\" class=\"logout\">)"

for root, _, files in os.walk(os.path.join(base_dir, 'templates')):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            modified = False
            # If admin sidebar
            if 'admin_dashboard' in content and 'admin_feedbacks' in content and "admin_sales" not in content and "admin_vendors" not in content:
                 content = re.sub(admin_target, admin_insert + r"\1", content, flags=re.DOTALL)
                 modified = True
            
            # If staff sidebar
            if 'staff_dashboard' in content and 'staff_sales' not in content and "url_for('logout')" in content:
                 content = re.sub(staff_target, staff_insert + r"\1", content, flags=re.DOTALL)
                 modified = True

            # In staff dashboard, add Sales to Quick Management box
            if file == 'dashboard.html' and 'staff' in root and 'Sales Overview' not in content and 'admin_sales' not in content:
                # Let's insert the Sales card to stats and quick actions
                
                # We need to add Sales card to stats grid if not exist
                sales_stat = """
                <div class="stat-card" style="border-bottom-color: #f59e0b;">
                    <div class="stat-info">
                        <h3>Total Sales</h3>
                        <div class="num" id="salesAmount">Loading...</div>
                    </div>
                    <div class="stat-icon" style="background: #fef3c7; color: #f59e0b;">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="12" y1="1" x2="12" y2="23" />
                            <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
                        </svg>
                    </div>
                </div>
                """
                content = re.sub(r'(</section>[\s\n]*<section class="actions-section">)', sales_stat + r'\n            \1', content)
                
                # Quick Management Card
                sales_btn = """
                    <a href="{{ url_for('staff_sales') }}" class="action-btn">
                        <span style="font-size: 2.2rem; font-weight: 400;">$</span>
                        Sales
                    </a>
                """
                content = re.sub(r'(<div class="actions-grid">\n)', r'\1' + sales_btn, content)
                
                # JS to fetch total sales
                js = """
    <script>
        document.addEventListener('DOMContentLoaded', () => {
            const fetchTotalSales = () => {
                const el = document.getElementById('salesAmount');
                if(!el) return;
                fetch(`/api/staff/sales?period=all`, { credentials: 'include' })
                    .then(res => res.json())
                    .then(data => {
                        el.innerText = '₹' + parseFloat(data.total_sales).toFixed(2);
                    })
                    .catch(err => {
                        console.error('Error fetching sales:', err);
                        el.innerText = 'Error';
                    });
            };
            fetchTotalSales();
        });
    </script>
</body>"""
                content = content.replace('</body>', js)
                modified = True
                
            if modified:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f'Modified {filepath}')

print('Done!')
