"""Check the curated F-16 publication tree before building a release."""
from pathlib import Path
import importlib.util,json,re,subprocess

root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('content',root/'tools/package_content.py')
content=importlib.util.module_from_spec(spec)
spec.loader.exec_module(content)
config=json.loads((root/'workshop/package.json').read_text(encoding='utf-8'))
mods=config['mods']
assert set(mods)=={'F16Falcon'}
layout=content.release_files(root,mods)
git=['git','-c','safe.directory='+root.as_posix(),'-C',str(root)]
entries=subprocess.check_output(git+['ls-files','--stage','-z']).decode('utf-8').strip('\0').split('\0')
files={}
for row in entries:
 metadata,name=row.split('\t',1)
 mode,blob,stage=metadata.split()
 assert stage=='0' and mode in {'100644','100755'},name
 files[name]=blob
approved={
 '.gitattributes','.gitignore','.github/workflows/release.yml','.github/workflows/checks.yml','README.md','LICENSE.md','build-workshop.py',
 'tools/package_content.py','tools/release_privacy.py','tools/github-release.py',
 'workshop/package.json','workshop/release-files.json','workshop/steam-baseline.json','workshop/localizations.json',
 'workshop/workshop.txt','workshop/preview.png','workshop/descriptions/english.txt','workshop/descriptions/russian.txt',
 'workshop/descriptions/schinese.txt','tests/RepositoryAudit.py','tests/PackageContentTests.py',
 'tests/GitHubReleaseTests.py','tests/ReleasePrivacyTests.py',
 'tests/VisualAssetTests.py','tests/IsometricRegistrationTests.lua','tests/F16ShaderCheck.java',
 'docs/ACE-COMBAT-LOADOUTS.ru.md','docs/F16-EQUIPMENT.ru.md','docs/F16-OPERATIONS.ru.md',
}
approved.update(name for name in files if re.fullmatch(r'release-notes/\d+\.\d+\.\d+\.txt',name))
for mod,base in mods.items():
 manifest=(root/base/'42/mod.info').read_text(encoding='utf-8')
 version=next(line.split('=',1)[1] for line in manifest.splitlines() if line.startswith('modversion='))
 approved.add('release-notes/'+version+'.txt')
 approved.update(base+'/'+part for part in layout[mod]['runtime']+layout[mod]['source'])
 license=base+'/common/info.license'
 approved.update({license,base+'/common/THIRD-PARTY-NOTICES.md'})
 terms=(root/license).read_text(encoding='utf-8')
 assert 'Please obtain prior permission' in terms and 'redistribute the mod' in terms
 assert 'GPL' in terms
assert set(files)<=approved,sorted(set(files)-approved)
for name in files:
 path=content.checked(root,name)
 content._privacy.scan(path.read_bytes(),name)
print('PASS public F-16 inventory and privacy checks:',len(files),'files.')
