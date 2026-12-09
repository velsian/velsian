from copy import deepcopy
from pathlib import Path
import base64
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
NAMESPACE = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NAMESPACE)


def make_avatar_panel():
    avatar = base64.b64encode((ROOT / 'source-avatar.png').read_bytes()).decode('ascii')
    panel = ET.Element(f'{{{NAMESPACE}}}svg', {
        'width': '370', 'height': '385', 'viewBox': '0 0 370 385',
        'font-family': 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
    })
    ET.SubElement(panel, f'{{{NAMESPACE}}}title').text = 'Original GitHub avatar of velsian'
    ET.SubElement(panel, f'{{{NAMESPACE}}}rect', {
        'x': '0.5', 'y': '0.5', 'width': '369', 'height': '384',
        'rx': '12', 'fill': '#101010', 'stroke': '#383838',
    })
    ET.SubElement(panel, f'{{{NAMESPACE}}}line', {
        'x1': '0', 'y1': '30', 'x2': '370', 'y2': '30', 'stroke': '#383838',
    })
    for index, color in enumerate(['#646464', '#8d8d8d', '#b8b8b8']):
        ET.SubElement(panel, f'{{{NAMESPACE}}}circle', {
            'cx': str(20 + index * 16), 'cy': '15', 'r': '5', 'fill': color,
        })
    ET.SubElement(panel, f'{{{NAMESPACE}}}text', {
        'x': '210', 'y': '19', 'text-anchor': 'middle',
        'fill': '#969696', 'font-size': '12',
    }).text = 'velsian / avatar'
    ET.SubElement(panel, f'{{{NAMESPACE}}}image', {
        'x': '20', 'y': '42', 'width': '330', 'height': '330',
        'preserveAspectRatio': 'xMidYMid meet', 'href': f'data:image/png;base64,{avatar}',
    })
    ET.ElementTree(panel).write(ROOT / 'avatar-panel.svg', encoding='utf-8', xml_declaration=True)


def compose(filename, width, height, panels):
    canvas = ET.Element(f'{{{NAMESPACE}}}svg', {
        'width': str(width), 'height': str(height),
        'viewBox': f'0 0 {width} {height}', 'role': 'img',
        'aria-labelledby': 'profile-title profile-description',
    })
    ET.SubElement(canvas, f'{{{NAMESPACE}}}title', {'id': 'profile-title'}).text = 'Velsian (@velsian)'
    ET.SubElement(canvas, f'{{{NAMESPACE}}}desc', {'id': 'profile-description'}).text = (
        'Original GitHub avatar and an animated terminal bio. '
        'Interested in networking and systems. Working with Go, Python, JavaScript, '
        'TypeScript, Linux, Git, Docker, and Kubernetes.'
    )
    for name, x, y, panel_width, panel_height in panels:
        panel = deepcopy(ET.parse(ROOT / name).getroot())
        panel.attrib.update(x=str(x), y=str(y), width=str(panel_width), height=str(panel_height))
        canvas.append(panel)
    ET.ElementTree(canvas).write(ROOT / filename, encoding='utf-8', xml_declaration=True)


def main():
    make_avatar_panel()
    commands = [
        ['make_info_card.py'],
        ['render_heatmap_svg.py'],
    ]
    for script, *arguments in commands:
        subprocess.run([sys.executable, str(ROOT / 'scripts' / script), *arguments], check=True)
    compose('profile-desktop.svg', 876, 385, [
        ('avatar-panel.svg', 0, 0, 370, 385),
        ('info-card.svg', 386, 0, 490, 385),
    ])
    compose('profile-mobile.svg', 490, 786, [
        ('avatar-panel.svg', 60, 0, 370, 385),
        ('info-card.svg', 0, 401, 490, 385),
    ])


if __name__ == '__main__':
    main()
