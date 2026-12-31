"""The film of the CurseForge page and the animation of the README, in one command. The pictures of the page are captures of the game.

    python tools/promo/promo.py animation    docs/media/deltasim.gif, for the README
    python tools/promo/promo.py film         apercus/promo/deltasim-en.mp4 and -fr.mp4, 1920 x 1080, 60 images a second. Not in the
                                             repository: too heavy. Ten minutes, needs numpy.

icons.js paints the icons, shots.py asks the addon for its windows, words and numbers, stage.html plays them, film.js takes the
pictures in Chromium (Node and Playwright), sound.py makes the sound. Nothing comes from Blizzard. The fonts are those of
tools/preview_fonts.sh. Add "again" to keep the answers of the last run: only the staging has changed."""
import subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=ROOT/'apercus/promo'
def run(*a):subprocess.run([str(q) for q in a],cwd=ROOT,check=True)
def main():
    what=[a for a in sys.argv[1:] if a in ('animation','film')] or ['animation'];OUT.mkdir(parents=True,exist_ok=True)
    if 'again' not in sys.argv:
        run('node',HERE/'icons.js',OUT);run(sys.executable,HERE/'shots.py',OUT)
    film=lambda *a:run('node',HERE/'film.js',OUT,*a)
    if 'animation' in what:
        film('loop','fr',ROOT/'docs/media/deltasim.gif',192)     # longer words: under 2 MB with fewer colours
    if 'film' in what:
        run(sys.executable,HERE/'sound.py',OUT/'sound.wav')
        for language in ('en','fr'):
            film('film',language,OUT/'mute.mp4')            # 200 MB with its grain: too heavy for a telephone
            run('ffmpeg','-loglevel','error','-y','-i',OUT/'mute.mp4','-i',OUT/'sound.wav','-c:v','libx264','-preset','medium','-crf','21','-x264-params','aq-mode=3','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','120','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',OUT/('deltasim-%s.mp4'%language))
if __name__=='__main__':main()
