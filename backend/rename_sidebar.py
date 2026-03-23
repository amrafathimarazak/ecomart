import os
import glob
import re

directory = r'c:\Users\HP\ecomart\backend\templates\admin'
files = glob.glob(os.path.join(directory, '*.html'))

replacements = [
    (r'(?sm)(<svg[^>]*>.*?</svg>\s*)Orders(\s*</a>)', r'\1Courier Assignment\2'),
    (r'(?sm)(<svg[^>]*>.*?</svg>\s*)Staff(\s*</a>)', r'\1Staff Management\2'),
    (r'(?sm)(<svg[^>]*>.*?</svg>\s*)Customers(\s*</a>)', r'\1Customer Management\2'),
    (r'(?sm)(<svg[^>]*>.*?</svg>\s*)Deliveries(\s*</a>)', r'\1Courier & Delivery Management\2'),
    (r'(?sm)(<svg[^>]*>.*?</svg>\s*)Feedbacks(\s*</a>)', r'\1Review & Feedback Management\2')
]

for filepath in files:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = content
    for pattern, repl in replacements:
        new_content = re.sub(pattern, repl, new_content)
        
    if content != new_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f'Updated sidebar in {os.path.basename(filepath)}')
