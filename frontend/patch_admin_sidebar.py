import os
import re

base_dir = r'c:\Users\HP\ecomart\backend\templates\admin'

new_sidebar_content = """<ul class="nav-links">
                <li><a href="{{ url_for('admin_dashboard') }}" {% if request.endpoint == 'admin_dashboard' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <rect x="3" y="3" width="7" height="7" />
                            <rect x="14" y="3" width="7" height="7" />
                            <rect x="14" y="14" width="7" height="7" />
                            <rect x="3" y="14" width="7" height="7" />
                        </svg>
                        Dashboard
                    </a></li>
                <li><a href="{{ url_for('admin_sales') }}" {% if request.endpoint == 'admin_sales' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="12" y1="1" x2="12" y2="23" />
                            <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
                        </svg>
                        Sales
                    </a></li>
                <li><a href="{{ url_for('admin_orders') }}" {% if request.endpoint == 'admin_orders' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                            <polyline points="14 2 14 8 20 8"></polyline>
                            <line x1="16" y1="13" x2="8" y2="13"></line>
                            <line x1="16" y1="17" x2="8" y2="17"></line>
                            <polyline points="10 9 9 9 8 9"></polyline>
                        </svg>
                        Orders
                    </a></li>
                <li><a href="{{ url_for('admin_products') }}" {% if request.endpoint == 'admin_products' and not request.args.get('filter') %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z" />
                            <line x1="3" y1="6" x2="21" y2="6" />
                            <path d="M16 10a4 4 0 0 1-8 0" />
                        </svg>
                        Products
                    </a></li>
                <li><a href="{{ url_for('admin_products') }}?filter=low_stock" {% if request.endpoint == 'admin_products' and request.args.get('filter') == 'low_stock' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
                            <line x1="12" y1="9" x2="12" y2="13" />
                            <line x1="12" y1="17" x2="12.01" y2="17" />
                        </svg>
                        Low Stock Items
                    </a></li>
                <li><a href="{{ url_for('admin_staff') }}" {% if request.endpoint == 'admin_staff' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M20 7h-9" />
                            <path d="M14 17H5" />
                            <circle cx="17" cy="17" r="3" />
                            <circle cx="7" cy="7" r="3" />
                        </svg>
                        Staff
                    </a></li>
                <li><a href="{{ url_for('admin_customers') }}" {% if request.endpoint == 'admin_customers' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                            <circle cx="9" cy="7" r="4" />
                            <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
                            <path d="M16 3.13a4 4 0 0 1 0 7.75" />
                        </svg>
                        Customers
                    </a></li>
                <li><a href="{{ url_for('admin_vendors') }}" {% if request.endpoint == 'admin_vendors' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M3 21h18" />
                            <path d="M5 21V7l8-4 8 4v14" />
                            <path d="M17 21v-8H7v8" />
                        </svg>
                        Vendors
                    </a></li>
                <li><a href="{{ url_for('admin_deliveries') }}" {% if request.endpoint == 'admin_deliveries' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <rect x="1" y="3" width="15" height="13" />
                            <polygon points="16 8 20 8 23 11 23 16 16 16 16 8" />
                            <circle cx="5.5" cy="18.5" r="2.5" />
                            <circle cx="18.5" cy="18.5" r="2.5" />
                        </svg>
                        Deliveries
                    </a></li>
                <li><a href="{{ url_for('admin_feedbacks') }}" {% if request.endpoint == 'admin_feedbacks' %}class="active"{% endif %}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path
                                d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
                        </svg>
                        Feedbacks
                    </a></li>

                <li><a href="{{ url_for('logout') }}" class="logout">"""

regex_pattern = r'<ul class="nav-links">.*?<li>\s*<a href=\"(?:\{\{\s*url_for\(\'logout\'\)\s*\}\}|\/logout)\"\s*class=\"logout\">'

for root, _, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.html'):
            filepath = os.path.join(root, f)
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Since some old templates might have hardcoded active class, we should also fix that
            # by completely replacing the nav-links ul block.
            new_content, count = re.subn(regex_pattern, new_sidebar_content, content, flags=re.DOTALL)
            
            if count > 0:
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                print(f"Patched {filepath}")

print("Done patching admin sidebars.")
