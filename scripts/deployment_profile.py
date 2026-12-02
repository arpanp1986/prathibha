"""Choose a conservative test profile against the last successful deployment."""
import json
import re
import subprocess
import sys
from pathlib import Path

def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()

def profile(paths, old_theme, new_theme):
    if old_theme!=new_theme:
        return 'full'
    for path in paths:
        if re.fullmatch(r'content/[^/]+\.json',path):
            continue
        if re.fullmatch(r'uploads/.+\.(?:jpe?g|png|webp|gif|avif|svg|ico)',path,re.I):
            continue
        return 'full'
    return 'fast' if paths else 'full'

def select(base,head):
    if not re.fullmatch(r'[0-9a-f]{40}',base or ''):
        return 'full'
    try:
        subprocess.run(['git','merge-base','--is-ancestor',base,head],check=True,capture_output=True)
        paths=git('diff','--no-renames','--name-only',base,head).splitlines()
        old=json.loads(git('show',base+':content/settings.json'))
        new=json.loads(git('show',head+':content/settings.json'))
        return profile(paths,old.get('theme','editorial'),new.get('theme','editorial'))
    except (subprocess.CalledProcessError,ValueError,TypeError):
        return 'full'

def self_test():
    assert profile(['content/home.json'],'editorial','editorial')=='fast'
    assert profile(['uploads/photo.webp','content/team.json'],'editorial','editorial')=='fast'
    assert profile(['assets/site.css','content/home.json'],'editorial','editorial')=='full'
    assert profile(['scripts/build.py'],'editorial','editorial')=='full'
    assert profile(['.pages.yml'],'editorial','editorial')=='full'
    assert profile(['uploads/script.js'],'editorial','editorial')=='full'
    assert profile(['content/settings.json'],'editorial','hope')=='full'
    assert profile([],'editorial','editorial')=='full'
    assert select('','HEAD')=='full'

if __name__=='__main__':
    if sys.argv[1:]==['--self-test']:
        self_test()
        print('PASS: deployment profile classification')
    else:
        print(select(sys.argv[1],sys.argv[2]))
