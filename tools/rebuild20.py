"""Regenerate JLU Campus 2.0 in a fresh directory using the released 1.8 model."""
from argparse import ArgumentParser
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
BASE='e5507e062448cbb0ddc64871e6e04850bacb8645'
HASH='6064931eb3a13f292b53e6eb1d809a613ff814256c10c0339c4125c864126ffa'


def main(base=BASE,digest=HASH,upgrade="source/upgrade20.py",description=__doc__):
    cli=ArgumentParser(description=description)
    cli.add_argument('--output',type=Path,required=True)
    cli.add_argument('--blender',default=os.environ.get('BLENDER_EXE','blender'))
    args=cli.parse_args()
    out=args.output.resolve()
    if out.exists():cli.error('Choose an unused output directory.')
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='.jlu20-',dir=out.parent) as folder:
        stage=Path(folder)
        scene=stage/'JLU.blend'
        def previous(path):
            with (stage/path).open('wb') as f:
                subprocess.run(['git','show',base+':'+path],stdout=f,check=True,cwd=ROOT)
        (stage/'docs').mkdir()
        previous('docs/camera.csv')
        previous('docs/validation.json')
        previous('JLU.blend')
        source=stage/'Original.blend'
        scene.rename(source)
        if sha256(source.read_bytes()).hexdigest()!=digest:
            raise ValueError('Unexpected base scene')
        shutil.copytree(ROOT/'assets',stage/'assets')
        def run(file,*scripts):
            options=[x for relative in scripts for x in ('-P',str(ROOT/relative))]
            subprocess.run([args.blender,'--factory-startup','-b',str(file),
                            '--disable-autoexec','--python-exit-code','1',*options],
                           env=dict(os.environ,JLU_OUTPUT=str(stage)),
                           cwd=ROOT,check=True)
        run(source,upgrade)
        source.unlink()
        tmp=stage/'Compact.blend'
        subprocess.run(['zstd','-19','-T4',str(scene),'-o',str(tmp)],check=True)
        if tmp.stat().st_size>=100*1024*1024:
            raise ValueError('Compressed model exceeds the GitHub file size limit')
        tmp.replace(scene)
        run(scene,'tools/sight17.py','tools/verify.py')
        stage.rename(out)
        print('Verified',out/scene.name)


if __name__=='__main__':
    main()
