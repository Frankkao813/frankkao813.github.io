#!/usr/bin/env python3
"""Run from the repository root AFTER copying this add-on into chirpy-starter."""
from pathlib import Path
import re

path = Path('_config.yml')
if not path.exists():
    raise SystemExit('Missing _config.yml: run from the Chirpy starter root.')

username = input('GitHub username: ').strip()
if not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?', username):
    raise SystemExit('Invalid GitHub username.')
repo = input(f'Repository name [{username}.github.io]: ').strip() or f'{username}.github.io'
if not re.fullmatch(r'[A-Za-z0-9_.-]+', repo):
    raise SystemExit('Invalid repository name.')
name = input('Displayed full name: ').strip() or username
site_url = f'https://{username}.github.io'
baseurl = '' if repo.lower() == f'{username}.github.io'.lower() else '/' + repo
content = path.read_text(encoding='utf-8')

# Replace only the original starter's top-level keys, preserving the rest.
def replace_top_level(key, value):
    global content
    pat = rf'(?m)^{re.escape(key)}:\s*[^\n]*$'
    replacement = f'{key}: "{value}"'
    content, n = re.subn(pat, lambda _: replacement, content, count=1)
    if n != 1:
        raise SystemExit(f'Cannot locate top-level config key: {key}')

for key, val in {'title': name, 'tagline': 'Systems, backend, and engineering notes',
                 'timezone': 'America/Chicago', 'url': site_url, 'baseurl': baseurl}.items():
    replace_top_level(key, val)

# Only replace values inside the matching blocks; avoid overwriting unrelated usernames.
content, n = re.subn(r'(?m)^(github:\s*\n\s+username:)\s*[^\n]*$',
                     lambda m: f'{m.group(1)} {username}', content, count=1)
if n != 1:
    raise SystemExit('Cannot locate github.username in config.')
content, n = re.subn(r'(?m)^(social:\s*\n\s+name:)\s*[^\n]*$',
                     lambda m: f'{m.group(1)} "{name}"', content, count=1)
if n != 1:
    raise SystemExit('Cannot locate social.name in config.')
# Remove starter example social links to avoid incorrect personal profiles.
content = content.replace('https://twitter.com/username', f'https://github.com/{username}')
content = content.replace('https://github.com/username', f'https://github.com/{username}')
path.write_text(content, encoding='utf-8')
print(f'Configured {site_url}{baseurl}/')
print('Review _config.yml before publishing, particularly social.email and links.')
