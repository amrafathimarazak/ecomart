import re

with open('backend/app.py', 'r', encoding='utf-8') as f:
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

with open('backend/app.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Modified backend/app.py')
