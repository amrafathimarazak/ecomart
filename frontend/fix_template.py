import re
path = r'c:\Users\HP\ecomart\backend\templates\admin\categories_manage.html'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

new_td = """                                        <td>
                                            {% if cat.image_url %}
                                            <img src="{{ url_for('static', filename='uploads/categories/' + cat.image_url) }}" class="cat-img">
                                            {% else %}
                                            <div class="cat-img bg-light d-flex align-items-center justify-content-center text-muted" style="font-size: 0.6rem">No Img</div>
                                            {% endif %}
                                        </td>"""

# Regex to catch the messy TD block
content = re.sub(r'<td>\s+{% if cat\.image_url %}.*?{% endif %}\s+<\/td>', new_td, content, flags=re.DOTALL)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print("SUCCESS")
