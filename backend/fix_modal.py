path = r'c:\Users\HP\ecomart\backend\templates\admin\orders_manage.html'

with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and remove the address block (lines containing the textarea and its wrapper)
new_lines = []
skip = False
for i, line in enumerate(lines):
    if 'Delivery Address (optional)' in line:
        # Remove this line and the previous <div class="mb-3"> line
        # Remove the last added line (which was the opening div)
        if new_lines and '<div class="mb-3">' in new_lines[-1]:
            new_lines.pop()
        skip = True
        continue
    if skip:
        if '</div>' in line:
            skip = False  # end of the block
        continue
    new_lines.append(line)

with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Done! Address box removed.')
