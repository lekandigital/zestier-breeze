"""Playwright coverage for the composer. Run with tools/with-gpu python3 tools/composer-test.py fix3/ui1."""
from capture import session, root
from playwright.sync_api import expect
from PIL import Image, ImageDraw
import json
import subprocess
import sys


def exercise(page, origin, out, video):
    page.set_default_timeout(7500)
    page.goto(origin + '/index.html')
    page.wait_for_function('window.ready || window.failure', timeout=35000)
    status = page.evaluate('window.failure || window.ready')
    assert isinstance(status, dict) and not status['glError'] and '3090 Ti' in status['gpu'], status
    assert [status[k] for k in ('width', 'height', 'dpr')] == [1535, 1024, 1]
    print(status, flush=True)
    saved = []

    def shot(name, h=460):
        page.wait_for_timeout(150)
        page.screenshot(path=out/(name+'.png'), clip=dict(x=388, y=89, width=716, height=h))
        saved.append(name)
        print(name, flush=True)

    def corner():
        return page.screenshot(clip=dict(x=0, y=0, width=24, height=24))

    def btn(name, scope=page):
        return scope.get_by_role('button', name=name, exact=True)

    def choose(name):
        btn(name, popup).click()

    def pick(path):
        with page.expect_file_chooser() as chooser:
            btn('Add photo or video').click()
        assert chooser.value.element.get_attribute('id') == 'post-media'
        chooser.value.set_files(str(path))

    def set_time(seconds):
        value = page.evaluate("""delta => {
          const t=new Date(Date.now()+delta*1000)
          return new Date(+t-t.getTimezoneOffset()*60000).toISOString().slice(0,t.getSeconds() ? 19 : 16)
        }""", seconds)
        field = popup.get_by_label('Publish at')
        field.click()
        field.fill(value)
        choose('Set schedule')

    def written(value):
        expect(text).to_have_value(value)

    text = page.get_by_role('textbox', name='Write a post')
    send = btn('Post')
    chips = page.locator('#draft-previews')
    popup = page.get_by_role('dialog')
    articles = page.locator('#feed article.published')
    newest = articles.first
    keyboard = page.keyboard
    expect(send).to_have_text('')
    expect(text).not_to_be_focused()
    expect(articles).to_have_count(0)
    written('')
    shot('01-idle', 206)
    original = corner()
    send.click()
    expect(text).to_be_focused()
    expect(articles).to_have_count(0)
    keyboard.type('blue B')
    written('blue B')
    assert corner() == original
    keyboard.press('Escape')
    written('')
    assert corner() == original
    btn('Compose').click()
    expect(text).to_be_focused()
    keyboard.type('Blue sky')
    keyboard.press('Home')
    for _ in range(4):
        keyboard.press('ArrowRight')
    keyboard.press('Tab')
    expect(btn('Add photo or video')).to_be_focused()
    shot('02-keyboard', 206)
    btn('Add emoji').click()
    expect(btn('Grinning face')).to_be_focused()
    shot('03-emoji')
    keyboard.press('ArrowDown')
    expect(btn('Smiling face')).to_be_focused()
    keyboard.press('Enter')
    written('Blue😊 sky')
    expect(text).to_be_focused()
    keyboard.press('End')
    keyboard.press('Enter')
    keyboard.type('Second line')
    written('Blue😊 sky\nSecond line')
    btn('Post audience').click()
    expect(btn('Everyone')).to_have_attribute('aria-pressed','true')
    shot('04-audience')
    choose('Followers')
    expect(btn('Post audience')).to_have_text('Followers')
    btn('Post audience').click()
    expect(btn('Followers')).to_have_attribute('aria-pressed','true')
    keyboard.press('Escape')
    written('Blue😊 sky\nSecond line')
    for name in ('Bubbles','Sunrise','Starlight'):
        btn('Add GIF').click()
        expect(popup.locator('img')).to_have_count(3)
        page.wait_for_function("Array.from(document.querySelectorAll('#popup img')).every(i=>i.naturalWidth>0)")
        if name == 'Bubbles':
            shot('05-gif')
        choose(name)
        page.wait_for_function("document.querySelector('#draft-previews img')?.naturalWidth>0")
        assert chips.locator('img').get_attribute('src').endswith(name.lower()+'.gif')
    btn('Create poll').click()
    expect(popup.get_by_label('Choice 1', exact=True)).to_be_focused()
    choose('Save poll')
    expect(popup).to_be_visible()
    keyboard.type('Sunrise')
    keyboard.press('Tab')
    keyboard.type('Sunset')
    choose('Add choice')
    keyboard.type('Midday')
    choose('Add choice')
    keyboard.type('Midnight')
    expect(btn('Add choice')).not_to_be_visible()
    shot('06-poll')
    choose('Remove choice 3')
    expect(popup.get_by_label('Choice 3', exact=True)).to_have_value('Midnight')
    choose('Save poll')
    btn('Create poll').click()
    expect(popup.get_by_label('Choice 2', exact=True)).to_have_value('Sunset')
    choose('Save poll')
    btn('Add location').click()
    keyboard.type('Bishop Beach')
    shot('07-location')
    keyboard.press('Enter')
    expect(chips).to_contain_text('Bishop Beach')
    btn('Schedule post').click()
    set_time(-90)
    expect(popup).to_be_visible()
    set_time(300)
    expect(send).to_have_text('Schedule')
    btn('Schedule post').click()
    shot('08-schedule')
    keyboard.press('Escape')
    assert corner() == original
    assert text.evaluate('el=>el.scrollHeight<=el.clientHeight'), 'The preview should accommodate two full lines'
    shot('09-preview', 206)
    btn('Remove schedule').click()
    expect(send).to_have_text('Post')
    send.click()
    expect(articles).to_have_count(1)
    expect(newest.locator('.copy')).to_have_text('Blue😊 sky\nSecond line')
    expect(newest.locator('.meta')).to_contain_text('Bishop Beach')
    expect(newest.locator('.meta')).to_contain_text('Followers')
    expect(newest.locator('img')).to_be_visible()
    expect(chips).to_be_empty()
    written('')
    expect(newest.locator('.vote')).to_have_count(3)
    btn('Midnight', newest).click()
    expect(btn('Midnight  ·  1', newest)).to_have_attribute('aria-pressed','true')
    shot('10-published-and-voted', 689)
    btn('Sunrise  ·  0', newest).click()
    expect(btn('Midnight  ·  0', newest)).to_have_attribute('aria-pressed','false')
    btn('Sunrise  ·  1', newest).click()
    expect(btn('Sunrise', newest)).to_have_attribute('aria-pressed','false')

    keyboard.press('b')
    page.wait_for_timeout(300)
    checker = corner()
    assert checker != original
    pick(root/'public/assets/checkerboard.png')
    page.wait_for_function("document.querySelector('#draft-previews img')?.naturalWidth>0")
    shot('11-photo-preview', 206)
    btn('Remove attachment').click()
    expect(chips).to_be_empty()
    pick(root/'public/assets/checkerboard.png')
    btn('Post audience').click()
    choose('Only me')
    send.click()
    expect(articles).to_have_count(2)
    expect(newest.locator('img')).to_be_visible()
    expect(newest.locator('.meta')).to_contain_text('Only me')
    shot('12-photo-article', 666)
    btn('Create poll').click()
    keyboard.type('Blue')
    keyboard.press('Tab')
    keyboard.type('Black')
    choose('Save poll')
    btn('Add location').click()
    keyboard.type('Boston')
    choose('Save location')
    btn('Remove poll').click()
    btn('Remove location').click()
    expect(chips).to_be_empty()
    pick(video)
    page.wait_for_function("document.querySelector('#draft-previews video')?.readyState>=2")
    shot('13-video-preview', 206)
    text.click()
    keyboard.type('A short video')
    keyboard.press('Control+Enter')
    expect(articles).to_have_count(3)
    page.wait_for_function("document.querySelector('.published video')?.readyState>=2")
    movie = newest.locator('video')
    assert movie.evaluate('v=>v.controls && v.videoWidth>0')
    movie.click()
    page.wait_for_function("document.querySelector('.published video')?.currentTime>0")
    shot('14-video-article', 704)
    assert corner() == checker

    text.click()
    keyboard.type('A note for later')
    btn('Schedule post').click()
    set_time(6)
    send.click()
    written('')
    expect(articles).to_have_count(3)
    btn('More').click()
    choose('Scheduled posts')
    expect(page.locator('.feed-panel')).to_contain_text('A note for later')
    shot('15-queue')
    expect(articles).to_have_count(4, timeout=10000)
    expect(newest.locator('.copy')).to_have_text('A note for later')
    shot('16-published-on-time', 458)
    btn('More').click()
    choose('Scheduled posts')
    expect(page.locator('.feed-panel')).to_contain_text('No scheduled posts')

    # Keep enlarged native crops separate. This contact sheet makes it easy to review all states.
    offset = 0
    coords = []
    for group in [saved[i:i+2] for i in range(0,len(saved),2)]:
        h = 0
        for i,name in enumerate(group):
            with Image.open(out/(name+'.png')) as im:
                h=max(h,im.height//2)
            coords.append((4+i*366,offset+20))
        offset += h+24
    sheet = Image.new('RGB', (2*366,offset), '#f2f8ff')
    draw = ImageDraw.Draw(sheet)
    for name,target in zip(saved,coords):
        with Image.open(out/(name+'.png')) as im:
            im.thumbnail((358,352), Image.Resampling.LANCZOS)
            sheet.paste(im,target)
        draw.text((target[0],target[1]-18),name,fill='#16467c')
    sheet.save(out/'overview.png')
    return status, saved


if __name__=='__main__':
    out = root/'artifacts'/sys.argv[1]/'composer'
    out.mkdir(parents=True,exist_ok=True)
    video = out/'upload.webm'
    if not video.exists():
        subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','testsrc2=size=320x180:rate=24',
                        '-t','3','-an','-c:v','libvpx','-threads','2',str(video)],check=True)
    with session() as (page,origin,history,errors):
        try:
            status, saved = exercise(page,origin,out,video)
            assert not errors,errors
            (out/'failure.png').unlink(missing_ok=True)
            (out/'report.json').write_text(json.dumps(dict(status=status,shots=saved,requests=history,errors=errors),indent=2))
        except Exception:
            page.screenshot(path=out/'failure.png')
            raise
