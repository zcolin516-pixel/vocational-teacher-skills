#!/usr/bin/env python3
"""职业教育教师技能包的目录、完整性检查、安装与团队打包；仅依赖 Python 标准库。"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import zipfile
from privacy_check import audit_project, audit_archive

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, 'reconfigure'):
        _stream.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path(__file__).resolve().parents[1]
IGNORED_DIRS = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.pytest_cache', '.mypy_cache'}
IGNORED_FILES = {'.DS_Store', '.env', 'local-config.md'}


def files(root: Path):
    for current, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS)
        for name in sorted(names):
            if name in IGNORED_FILES or name.endswith(('.pyc', '.pyo')):
                continue
            path = Path(current) / name
            if path.is_symlink():
                raise ValueError(f'技能内不应包含指向包外的软链：{path}')
            if path.is_file():
                yield path


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in files(root):
        relative = path.relative_to(root).as_posix().encode('utf-8')
        content = path.read_bytes()
        digest.update(len(relative).to_bytes(8, 'big'))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, 'big'))
        digest.update(content)
    return digest.hexdigest()


def tree_stats(root: Path, replacements: dict[Path, bytes] | None = None) -> tuple[int, str]:
    replacements = replacements or {}
    count = 0
    digest = hashlib.sha256()
    for path in files(root):
        count += 1
        relative = path.relative_to(root).as_posix().encode('utf-8')
        content = replacements[path] if path in replacements else path.read_bytes()
        digest.update(len(relative).to_bytes(8, 'big'))
        digest.update(relative)
        digest.update(len(content).to_bytes(8, 'big'))
        digest.update(content)
    return count, digest.hexdigest()


def catalog():
    return json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))


def select(args, data):
    entries = data['skills']
    if getattr(args, 'skill', None):
        wanted = set(args.skill)
        unknown = wanted - {x['id'] for x in entries}
        if unknown:
            raise ValueError('目录里没有这些技能：' + '、'.join(sorted(unknown)))
        chosen = [x for x in entries if x['id'] in wanted]
    else:
        profile = getattr(args, 'profile', 'team')
        chosen = [x for x in entries if x['scope'] == 'team' and (profile != 'core' or x.get('core'))]
    by_name = {x['id']: x for x in entries}
    wanted = {x['id'] for x in chosen}
    pending = list(wanted)
    while pending:
        for name in by_name[pending.pop()].get('depends_on', []):
            if name not in by_name:
                raise ValueError(f'清单缺少依赖技能：{name}')
            if name not in wanted:
                wanted.add(name)
                pending.append(name)
    return [x for x in entries if x['id'] in wanted]


def check(data, entries=None):
    entries = data['skills'] if entries is None else entries
    errors = audit_project(ROOT)
    external_ids = {item['id'] for item in data.get('external_tools', [])}
    for item in entries:
        for dependency in item.get('external_tools', []):
            if dependency not in external_ids:
                errors.append(f"{item['id']}：缺少外部工具入口 {dependency}")
        folder = ROOT / item['path']
        entry = folder / 'SKILL.md'
        if not entry.is_file():
            errors.append(f"{item['id']}：缺 SKILL.md")
            continue
        text = entry.read_text(encoding='utf-8')
        if not re.search(r'^name:\s*["\']?' + re.escape(item['id']) + r'["\']?\s*$', text, re.M):
            errors.append(f"{item['id']}：frontmatter 名称不一致")
        if not re.search(r'^description:\s*(?:>|\||\S)', text, re.M):
            errors.append(f"{item['id']}：缺 description")
        count, actual_hash = tree_stats(folder)
        if 'file_count' in item and count != item['file_count']:
            errors.append(f"{item['id']}：文件数与清单不一致（实际 {count}，清单 {item['file_count']}）")
        if actual_hash != item['sha256']:
            errors.append(f"{item['id']}：文件与收录清单不一致；修改后更新 catalog.json 的哈希")
        for relative in list(item.get('required_files', [])) + list(item.get('license_files', [])):
            if not (folder / relative).is_file():
                errors.append(f"{item['id']}：缺声明文件 {relative}")
        prose = re.sub(r'```[\s\S]*?```', '', text)
        prose = re.sub(r'`[^`\n]+`', '', prose)
        for target in re.findall(r'\]\(([^)]+)\)', prose):
            target = target.strip('<>').split('#', 1)[0]
            if not target or target.lower() in {'url', 'xxx.gif'} or ':' in target or target.startswith(('/', '~')):
                continue
            if any(t in target for t in ('<', '>', '{', '}', '*', ' ', '\\')):
                continue
            if not (folder / target).exists():
                errors.append(f"{item['id']}：入口引用不存在 {target}")
    return errors


def install(args, entries):
    home = Path.home()
    destinations = {
        'agents': home / '.agents/skills',
        'codex': Path(os.environ.get('CODEX_HOME', home / '.codex')) / 'skills',
        'claude': home / '.claude/skills',
        'workbuddy': home / '.workbuddy/skills',
    }
    destination = Path(args.directory).expanduser().absolute() if args.directory else destinations[args.target]
    print(f'目标目录：{destination}')
    if not args.apply:
        print('当前为预览；加 --apply 才复制文件。同名技能会保留。')
    copied = skipped = 0
    for item in entries:
        target = destination / item['id']
        if target.exists() or target.is_symlink():
            print(f"保留已有：{item['id']}")
            skipped += 1
            continue
        print(('安装：' if args.apply else '将安装：') + item['id'])
        if args.apply:
            target.mkdir(parents=True, exist_ok=False)
            try:
                source = ROOT / item['path']
                for path in files(source):
                    output = target / path.relative_to(source)
                    output.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, output)
                template = target / 'local-config.example.md'
                if template.is_file():
                    shutil.copy2(template, target / 'local-config.md')
            except Exception:
                shutil.rmtree(target)
                raise
        copied += 1
    print(f"{'已安装' if args.apply else '预计安装'} {copied} 个；保留已有 {skipped} 个。")
    if args.apply:
        print('新开或重载 agent 会话后生效。软件依赖和办公账号按技能现场配置。')


def package(args, data):
    entries = select(args, data)
    errors = check(data, entries)
    if errors:
        raise ValueError('\n'.join(errors))
    if args.output:
        output = Path(args.output).expanduser().absolute()
    elif getattr(args, 'skill', None) and len(args.skill) == 1:
        output = ROOT / f"dist/职业教育教师-skill-{args.skill[0]}.zip"
    elif getattr(args, 'profile', 'team') == 'core':
        output = ROOT / 'dist/职业教育教师-skills-核心版.zip'
    else:
        output = ROOT / 'dist/职业教育教师-skills-完整版.zip'
    output.parent.mkdir(parents=True, exist_ok=True)
    portable = {k: v for k, v in data.items() if k != 'skills'}
    included = {item['id'] for item in entries}
    skill_link = re.compile(r"\]\((?:skills/|\.\./\.\./)([^/]+)/SKILL\.md\)")
    replacements = {}
    for relative in ('README.md', 'skills/vocational-teacher/references/skill-map.md'):
        path = ROOT / relative
        lines = path.read_text(encoding='utf-8').splitlines(keepends=True)
        filtered = [
            line for line in lines
            if not line.startswith('|') or all(name in included for name in skill_link.findall(line))
        ]
        if filtered != lines:
            replacements[path] = ''.join(filtered).encode('utf-8')
    portable['skills'] = [dict(item) for item in entries]
    for item in portable['skills']:
        folder = ROOT / item['path']
        if any(path.is_relative_to(folder) for path in replacements):
            item['file_count'], item['sha256'] = tree_stats(folder, replacements)
    prefix = 'vocational-teacher-skills'
    handle, temporary = tempfile.mkstemp(prefix='.vts-package-', suffix='.tmp', dir=output.parent)
    os.close(handle)
    try:
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            def add(path, relative):
                name = f'{prefix}/{relative}'
                if path in replacements:
                    archive.writestr(name, replacements[path])
                else:
                    archive.write(path, name)
            for name in [
                'README.md',
                'AGENTS.md',
                'CLAUDE.md',
                '.gitignore',
                '.gitattributes',
                'THIRD_PARTY.md',
                'scripts/skillpack.py',
                'scripts/privacy_check.py',
                'docs/同事上手.md',
                'docs/来源更新记录.md',
            ]:
                p = ROOT / name
                if p.is_file():
                    add(p, name)
            archive.writestr(f'{prefix}/catalog.json', json.dumps(portable, ensure_ascii=False, indent=2) + '\n')
            for item in entries:
                source = ROOT / item['path']
                for path in files(source):
                    add(path, f"{item['path']}/{path.relative_to(source).as_posix()}")
        privacy_issues = audit_archive(temporary, ROOT)
        if privacy_issues:
            raise ValueError('\n'.join(privacy_issues))
        Path(temporary).replace(output)
    finally:
        Path(temporary).unlink(missing_ok=True)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix('.zip.sha256').write_text(f'{digest}  {output.name}\n', encoding='utf-8')
    print(json.dumps({'file': str(output), 'skills': len(entries), 'bytes': output.stat().st_size, 'sha256': digest}, ensure_ascii=False))


def doctor():
    print('=== 命令行工具检查 ===')
    for name in ['python', 'python3', 'git', 'node', 'npm', 'ffmpeg', 'ffprobe', 'soffice', 'wps', 'pandoc', 'uv', 'dws', 'ego-browser']:
        found = shutil.which(name)
        if name == 'python3' and found and 'WindowsApps' in found:
            found = f'{found}（Windows 应用商店占位符，Windows 请使用 python）'
        print(f"{name}: {found or '未在 PATH 找到'}")
    print('\n=== 常用 Python 库检查 ===')
    for mod in ['docx', 'openpyxl', 'pandas', 'playwright', 'fitz', 'markitdown']:
        spec = importlib.util.find_spec(mod)
        print(f"{mod}: {'已安装' if spec is not None else '未安装（用到对应技能时再装）'}")
    print('\n这只检查当前 Python 环境与 PATH，不验证登录态、WPS COM、模型资源或办公权限。')


def sync_hashes(data):
    updated = 0
    for item in data['skills']:
        folder = ROOT / item['path']
        if not folder.is_dir():
            raise ValueError(f"缺少技能目录：{item['path']}")
        count, digest = tree_stats(folder)
        if item.get('file_count') != count or item.get('sha256') != digest:
            item['file_count'] = count
            item['sha256'] = digest
            updated += 1
    (ROOT / 'catalog.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'已同步 catalog.json 哈希：更新 {updated} 项，共 {len(data["skills"])} 个技能。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ['list', 'check', 'install', 'package']:
        command = commands.add_parser(name)
        command.add_argument('--profile', choices=['core', 'team'], default='team')
        command.add_argument('--skill', action='append', help='可多次传入，精确指定技能')
        if name == 'install':
            command.add_argument('--target', choices=['agents', 'codex', 'claude', 'workbuddy'], default='workbuddy')
            command.add_argument('--directory', help='自定义技能安装目录；优先于 --target')
            command.add_argument('--apply', action='store_true', help='实际复制；不覆盖已有技能')
        if name == 'package':
            command.add_argument('--output', help='指定导出压缩包路径')
    commands.add_parser('doctor')
    commands.add_parser('sync-hashes')
    args = parser.parse_args()
    data = catalog()
    if args.command == 'doctor':
        doctor()
    elif args.command == 'sync-hashes':
        sync_hashes(data)
    elif args.command == 'package':
        package(args, data)
    else:
        entries = select(args, data)
        if args.command == 'list':
            for item in entries:
                tag = 'core' if item.get('core') else 'team'
                print(f"{item['category']} | {item['id']} | {item['title']} | {tag}")
            print(f'共 {len(entries)} 个随附技能。')
            for item in data.get('external_tools', []):
                print(f"外部官方工具（按需） | {item['title']} | {item['homepage']}")
        elif args.command == 'check':
            errors = check(data, entries)
            if errors:
                print('\n'.join(errors), file=sys.stderr)
                return 1
            print(f'通过：{len(entries)} 个技能的名称、文件数、内容哈希、必需文件、隐私审计与入口链接。')
        elif args.command == 'install':
            errors = check(data, entries)
            if errors:
                raise ValueError('\n'.join(errors))
            install(args, entries)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f'未完成：{exc}', file=sys.stderr)
        raise SystemExit(1)
