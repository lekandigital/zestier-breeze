"""Exercise nested navigation and post actions. Run via tools/with-gpu python3 tools/secondary-test.py fix3/final."""
import sys
from PIL import Image, ImageDraw
from fix1 import page, sizes, shot, write
from stream import root

out = root/'artifacts'/sys.argv[1]/'secondary'
captures = []
states = []


def contact_sheet():
    cols, w, h = 4, 372, 266
    sheet = Image.new('RGB', (cols*w, h*((len(captures)+cols-1)//cols)), '#18304a')
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(captures):
        x, y = (index % cols)*w+5, (index // cols)*h+3
        with Image.open(path) as image:
            image.thumbnail((362, 240), Image.Resampling.LANCZOS)
            sheet.paste(image, (x,y))
        draw.text((x,y+243), path.stem, fill='white')
    sheet.save(out/'contact.jpg', quality=94)


with page(out, sizes['native']) as p:
    p.set_default_timeout(8500)
    feed = p.locator('#feed')
    rows = feed.locator('article')
    nav = p.locator('nav')
    popup = p.locator('#popup')
    search = p.locator('#search input')
    press, type_text = p.keyboard.press, p.keyboard.type

    def btn(label, scope=p):
        return scope.get_by_role('button', name=label, exact=True)

    def click(label, scope=p):
        btn(label, scope).click()

    def article(n):
        return feed.get_by_role('article', name='Post '+str(n), exact=True)

    def check_rows(*expected):
        ids = rows.evaluate_all("nodes=>nodes.map(el=>Number(el.ariaLabel.split(' ')[1]))")
        assert ids == list(expected), (ids, expected, feed.inner_text())

    def sub(anchor, action, scope=nav):
        click(anchor, scope)
        click(action, popup)

    def record(label):
        p.wait_for_timeout(160)
        f = shot(p, out, f'{len(captures)+1:02d}-{label}')
        captures.append(f)
        states.append(dict(name=label, heading=feed.locator('.feed-heading strong').all_text_contents(),
                           dialog=popup.locator('h2').all_text_contents(), posts=rows.count()))
        print('secondary', label, flush=True)

    def search_result(topic, *expected):
        assert search.input_value() == topic
        assert search.evaluate('e=>document.activeElement===e')
        assert btn('Search', nav).get_attribute('aria-current') == 'page'
        check_rows(*expected)

    def publish(copy, audience):
        click('Compose', nav)
        type_text(copy)
        sub('Post audience', audience, p)
        click('Post')

    # Follow the original avatar into the author filter and local notes.
    check_rows(1,2,3,4)
    sub('View profile','View posts',article(2))
    assert 'Posts by this author' in feed.inner_text()
    check_rows(2)
    record('original-author')
    sub('View profile','Save a note',article(2))
    p.get_by_label('Message',exact=True).click()
    type_text('Remember the tide pools')
    click('Save note',feed)
    click('Home',nav)
    click('Messages',nav)
    assert 'Remember the tide pools' in feed.inner_text()
    record('saved-note')

    # Distinct audiences let the same articles exercise different views.
    public = 'Photography and Nature by the sea'
    followers = 'A Travel sketch for the crew'
    publish(public,'Everyone')
    publish(followers,'Followers')
    check_rows(6,5,1,2,3,4)
    sub('View profile','View posts',article(6))
    assert 'Your posts' in feed.inner_text()
    check_rows(6,5)
    record('own-profile')
    click('Communities',nav)
    check_rows(6)
    record('followers')
    click('More topics')
    click('Explore all topics',p.locator('#topics'))
    check_rows(5)
    record('all-topics')
    click('More topics')
    click('Nature',feed)
    search_result('Nature',5)
    record('explore-search')

    # A reply is independently searchable and contributes to activity.
    click('Reply', article(5))
    type_text('Design details')
    press('Control+Enter')
    assert not popup.count()
    click('Like',article(5))
    click('Repost',article(5))
    sub('Post options','Bookmark',article(5))
    click('View activity', article(5))
    for metric in ('Replies','Likes','Reposts'):
        assert metric+' · 1' in popup.inner_text()
    record('counts')
    click('Close',popup)
    click('View notifications')
    for label in ('Posted','Replied to','Liked','Reposted'):
        assert label+' post 5' in feed.inner_text()
    record('notifications')
    for label, action in [('Liked','Like'),('Reposted','Repost'),('Bookmarks',None)]:
        click('Lists',nav)
        click(label,feed)
        check_rows(5)
        if action:
            assert btn(action,article(5)).get_attribute('aria-pressed')=='true'
        record('list-'+label.lower())
        if action:
            click(action,article(5))
            check_rows()
            assert 'Nothing here yet' in feed.inner_text()

    sub('Account options','Bookmarks')
    check_rows(5)
    sub('Post options','Share',article(5))
    sharing = popup.get_by_label('Share text',exact=True)
    assert sharing.input_value()==public and sharing.evaluate('e=>e.readOnly')
    record('share-from-options')
    click('Close',popup)
    sub('Account options','Scheduled posts')
    assert 'No scheduled posts' in feed.inner_text()
    record('account-scheduled')
    sub('Account options','Profile')
    check_rows(6,5)
    sub('Post options','Delete post',article(5))
    check_rows(6)
    record('own-post-deleted')
    sub('Account options','Bookmarks')
    check_rows()
    sub('Account options','Hidden posts')
    assert btn('Restore post 5',feed).is_visible()
    record('account-restore')
    click('Restore post 5',feed)
    check_rows(6,5,1,2,3,4)
    assert article(5).locator('.copy').inner_text()==public
    sub('Account options','Bookmarks')
    check_rows(5)
    sub('More','Hidden posts')
    assert 'No hidden posts' in feed.inner_text()
    record('restored')

    # Topic menu, pinning, discovery card and saved-topic search.
    for topic, number in [('Photography',5), ('Design',5), ('Nature',5), ('Travel',6)]:
        sub(topic+' options','Search posts',p)
        search_result(topic,number)
        record('topic-'+topic.lower())
        press('Escape')
    sub('Design options','Save topic',p)
    sub('Featured card','Saved topics',p)
    assert btn('Design',feed).is_visible()
    record('card-saved')
    click('Design',feed)
    search_result('Design',5)
    sub('More','Saved topics')
    assert btn('Design',feed).is_visible()
    sub('Design options','Unsave topic',p)
    assert 'No saved topics' in feed.inner_text()
    record('unsaved')
    sub('More','Scheduled posts')
    assert 'No scheduled posts' in feed.inner_text()
    sub('More','Background settings')
    assert btn('Choose a file',popup).is_visible()
    record('more-settings')
    click('Checkerboard',popup)
    p.wait_for_timeout(300)
    click('Premium',nav)
    click('Change background',feed)
    assert popup.locator('h2').inner_text()=='Background'
    record('premium-settings')
    click('Original wallpaper',popup)

    # No caption on this post. Sharing should offer the poll choices.
    click('Compose',nav)
    click('Create poll')
    type_text('Sea')
    press('Tab')
    type_text('Sky')
    click('Save poll',popup)
    click('Post')
    check_rows(7,6,5,1,2,3,4)
    sub('Post options','Share',article(7))
    assert sharing.input_value()=='Sea / Sky'
    record('share-poll')
    press('Escape')
    search.click()
    type_text('Sky')
    press('Enter')
    search_result('Sky',7)
    record('poll-search')
    press('Escape')
    check_rows(7,6,5,1,2,3,4)

    write(out,'cases',states)
    contact_sheet()
    print('Verified secondary actions with',len(captures),'screenshots.',flush=True)
