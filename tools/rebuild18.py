"""Rebuild the Blender 1.8 flight in a separate directory, without Godot."""
from argparse import ArgumentParser
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
BASE='3dbeddd928273eebe1508e1c208535146ab0057a'
SHA256='65ad4c5288fade5fa2458f4070607788abca4e1ad5646e99181ed536e3922644'

def main(upgrades=(),version='1.8'):
    cli=ArgumentParser(description=f'Rebuild the JLU Campus {version} flight')
    cli.add_argument('--game',type=Path,default=ROOT.parent/'JLU-Summer-Game')
    cli.add_argument('--output',type=Path,required=True,help='New output directory')
    cli.add_argument('--blender',default=os.environ.get('BLENDER_EXE','blender'))
    args=cli.parse_args()
    game=args.game.resolve()
    out=args.output.resolve()
    if out.exists():cli.error('Choose a new output directory.')
    if not (game/'tools/scene17.py').is_file():
        cli.error(f'Specify a JLU-Summer-Game {version} checkout with --game.')
    for tool in ('git','zstd',args.blender):
        if not shutil.which(tool):cli.error('Executable missing: '+tool)
    subprocess.run([sys.executable,'-c','import numpy,shapely;assert hasattr(shapely,"constrained_delaunay_triangles")'],check=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='.jlu18-',dir=out.parent) as folder:
        work=Path(folder)
        original=work/'Original.blend'
        with original.open('wb') as target:
            subprocess.run(['git','show',BASE+':JLU.blend'],cwd=ROOT,stdout=target,check=True)
        if hashlib.sha256(original.read_bytes()).hexdigest()!=SHA256:
            raise ValueError('Unexpected 3dbeddd scene. Check the local Git history.')
        # Keep the Blender run entirely separate from the game QA directory.
        inputs=work/'inputs'
        (inputs/'qa').mkdir(parents=True)
        for src in [*(game/'tools').glob('*.py'),game/'tools/typeface/MaShanZheng-Regular.ttf',
                    game/'tools/nature/trees.raw',game/'game/street/willows.txt',
                    game/'game/world/insc.jpg',game/'game/world/land.jlu']:
            destination=inputs/src.relative_to(game)
            destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,destination)
        build=work/'build'
        build.mkdir()
        shutil.copytree(ROOT/'assets',build/'assets')
        env=dict(os.environ,JLU_GAME=str(inputs),JLU_OUTPUT=str(build),
                 JLU_PYTHON=sys.executable,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
        def blender(file,script):
            cmd=[args.blender,'--factory-startup','-b',str(file),'--disable-autoexec',
                 '--python-exit-code','1','-P',str(ROOT/script)]
            subprocess.run(cmd,cwd=ROOT,check=True,env=env)
        blender(original,'source/upgrade18.py')
        scene=build/'JLU.blend'
        for name in upgrades:
            original=build/'Previous.blend'
            scene.rename(original)
            blender(original,'source/'+name+'.py')
            original.unlink()
        # A lossless Zstandard stream is read natively by Blender 5.3.
        compact=work/'compact.blend'
        subprocess.run(['zstd','-19','-T4',str(scene),'-o',str(compact)],check=True)
        if compact.stat().st_size>=100*1024*1024:
            raise ValueError('Compressed scene exceeds the size limit for ordinary GitHub blobs.')
        compact.replace(scene)
        blender(scene,'tools/sight17.py')
        blender(scene,'tools/verify.py')
        build.rename(out)
        print('Ready:',out/'JLU.blend')

if __name__=='__main__':
    main()
