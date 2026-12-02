import argparse
import json
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

def render(brief):
    title = brief["title"].strip()
    tip = brief["tip"].strip()
    if not title or not tip or len(title) > 100 or len(tip) > 150:
        raise ValueError("Provide a title of up to 100 characters and a tip of up to 150.")

    def lines(value, width, start, gap, size, color):
        return "\n".join(
            f'<text x="85" y="{start + index * gap}" font-size="{size}" fill="{color}">{escape(line)}</text>'
            for index, line in enumerate(textwrap.wrap(value, width))
        )

    headings = lines(title, 23, 335, 78, 66, "#173a30")
    details = lines(tip, 32, 1030, 52, 39, "#244d40")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1500" width="1000" height="1500" role="img">
<title>{escape(title)}</title>
<desc>{escape(tip)}</desc>
<rect width="1000" height="1500" fill="#f3f5ee"/>
<g font-family="sans-serif">
<text x="85" y="152" font-size="32" fill="#244d40">Smart Laundry Spaces</text>
<path d="M85 195H915" stroke="#8eae9e" stroke-width="3"/>
{headings}
<rect x="85" y="780" width="500" height="160" rx="20" fill="#d4e6db" stroke="#356656" stroke-width="6"/>
<circle cx="335" cy="860" r="55" fill="none" stroke="#356656" stroke-width="8"/>
<path d="M625 860H850m-225 0 24-24m-24 24 24 24m201-24-24-24m24 24-24 24m88-80v160" fill="none" stroke="#356656" stroke-width="7"/>
{details}
</g>
</svg>
'''

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("brief", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(render(json.loads(args.brief.read_text(encoding="utf-8"))), encoding="utf-8")
