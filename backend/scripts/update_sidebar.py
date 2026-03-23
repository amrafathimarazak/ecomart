import os
import re

template_dir = 'c:/Users/HP/ecomart/backend/templates/admin/'

# Regex to find the <li ... Low Stock Items ... </li> block.
# We will look for <li>... Low Stock Items ... </li>
# Actually, it's easier to find it using regex dotall
pattern_low_stock = re.compile(r'<li>\s*<a href="\{\{ url_for\(\'admin_products\'\) \}\}\?filter=low_stock".*?Low Stock Items\s*</a>\s*</li>', re.DOTALL)

for filename in os.listdir(template_dir):
    if filename.endswith('.html'):
        filepath = os.path.join(template_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Remove Low Stock Items block
        new_content = re.sub(pattern_low_stock, '', content)

        # Rename 'Products' to 'Product Management' in the sidebar link
        # The products link looks like:
        # <li><a href="{{ url_for('admin_products') }}" ...>
        #     <svg ...> ... </svg>
        #     Products
        # </a></li>
        # Let's use a regex to replace the text "Products" exactly where it belongs to this link
        
        # We can just do a precise replace for the sidebar if there's consistency:
        # Looking at products.html:
        #                        </svg>
        #                        Products
        #                    </a></li>
        
        new_content = new_content.replace('</svg>\n                        Products\n                    </a></li>', '</svg>\n                        Product Management\n                    </a></li>')
        
        # Also, check if there's any other spacing variants
        new_content = re.sub(r'</svg>\s+Products\s+</a></li>', '</svg>\n                        Product Management\n                    </a></li>', new_content)

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"Updated {filename}")
