# Controls and browser checks

The artwork starts blank. The blue selection marks the current view. The page keeps posts, attachments, schedules, votes, messages, bookmarks and activity in memory for this tab. Reloading resets the session. There are no remote accounts or posts. The audience setting categorizes local posts. The page sends nothing to other people.

The tests use Playwright against the local page with headless Chromium. To repeat them from the project directory use `tools/check-fix4`. The [test captures](artifacts/fix4/final/) include full PNGs for the states below. The numbers in the main interaction gallery refer to [native captures](artifacts/fix4/final/native/interactions/). The other sizes exercise the same controls with a shorter set of repeated row checks.

## Navigation and search

| Control | Behavior | Browser check |
| --- | --- | --- |
| Bird and Home | Return to the top of the full feed | Tab to the bird and press Enter, then click both from other views. Check row count and current selection |
| Sidebar magnifier | Select Search and focus the search field | Click, type and submit a matching fragment. Inspect 01 and 44 |
| Top search capsule and magnifier | Enter or click the lens to search local text, replies, poll choices and locations. Escape clears the query | Type in the field and submit with each method. Check matching rows, empty results, restored feed and focus. See 44–45 and the secondary gallery |
| Bell and blue notification dot | Show local activity | Click both, then check the feed for posts, likes, reposts and replies after interacting |
| Envelope | Keep a private note in this session | Type a note, save with Enter or Save note and revisit Messages |
| Compass | Explore public posts or search any of the four topics | Click Explore and Nature, then verify the search value and matching post |
| Bookmark | Open bookmarked posts | Bookmark a row, find it in the filtered feed and remove it |
| Lists | Filter by Liked, Reposted or Bookmarks | Exercise all three with one matching post and undo the reactions |
| People | Show the Followers view | Publish for Everyone and Followers and verify only the latter appears |
| X | Open Premium appearance settings | Toggle reduced motion twice and open the background menu |
| Profile | Show your posts | Publish two posts and check profile row IDs |
| Circled ellipsis | Show scheduled posts, hidden posts, saved topics or background settings | Open every submenu, inspect the queue and restore hidden content |
| Blue feather | Activate the composer | Click and verify editor focus and text entry |
| Lower account panel and circle | Open your profile | Click the account button. See 13 |
| Account ellipsis | Open Profile, Bookmarks, Scheduled posts or Hidden posts | Click all four, including restoring a deleted post |
| View heading × | Return to Home | Click from a filtered list and navigate again |

The moving selected lens was captured at each of its 11 destinations in [the first interaction sheet](artifacts/fix4/final/native/interactions/contact-0.jpg).

## Composer

| Control | Behavior | Browser check |
| --- | --- | --- |
| Writing area | Edit a multiline draft with a visible caret | Type, insert a newline, place the caret, press Escape to clear and Tab to the tools |
| Picture | Select an image or video using a separate attachment picker | Intercept the browser chooser, supply a real file, inspect its preview, remove, attach again and publish. Click the posted video and verify advancing playback |
| Blank square | Pick a local animated GIF | Open all three choices in turn and check decoded previews. Publish the selected GIF |
| Poll | Add, edit and remove up to four choices with a minimum of two | Try an empty poll, create four answers, remove one, reopen it and publish |
| Poll answers | Vote, change the vote or undo it | Click two different choices and click again. Check totals and pressed states |
| Smile | Insert an emoji at the current selection | Use arrows and Enter and assert the exact resulting text |
| Calendar | Choose local delivery time while this tab is open | Reject a past time, set or remove a future time, inspect Scheduled posts and wait for publication. Check that editing a note, search or reply survives a scheduled arrival |
| Pin | Attach a typed place name | Save a location via Enter and via Save location, inspect the byline, remove the chip and check wrapping of an 80-character name |
| Globe and chevron | Choose Everyone, Followers or Only me | Check pressed state, select each audience and verify the byline and relevant feed filters |
| Preview × buttons | Remove media, poll, location or schedule independently | Click each button and check the remaining chips and publish label |
| Blue Post button | Publish or schedule the draft. Ctrl+Enter or ⌘+Enter also submits | Try an empty draft, submit via click and Ctrl+Enter, inspect the newest glass card and verify the draft resets. Cmd uses the same handler and was not tested on macOS |

See the [16 composer states](artifacts/fix4/final/composer/overview.png) and [scheduled-arrival cases](artifacts/fix4/final/edge-cases/).

## Feed

| Control | Behavior | Browser check |
| --- | --- | --- |
| Scrollable feed | Scroll through new and original entries, with glass avatars and row dividers following their posts | Add several posts, use the mouse wheel and check scroll position and screenshot 47 |
| Original and new avatar circles | View the author's posts or open personal notes for an original entry | Click all three visible avatars and a new one, follow both profile filters and save a note |
| Reply | Show the local thread and submit a reply | Submit by button and Ctrl+Enter. Check count, reopen and search the reply |
| Repost and heart | Toggle independent reactions | Click both on each original action row. Verify on and off states, changes in Lists and counts |
| Bar chart | Show likes, reposts and replies | Open on all three initial action rows and confirm all three counts on a new post |
| Share | Display selectable share text and a copy button | Open each initial share dialog, copy through Chromium and check closing. Inspect text for ordinary and poll-only posts. When clipboard access fails the field selects its text for manual copying |
| Four original ellipses and each new post's ellipsis | Bookmark, unbookmark, share, hide an original post or delete a new one | Open all four original menus and a new one. Exercise every action, restore the hidden and deleted rows and verify order |
| Restore post | Recover a hidden or deleted row including its state | Hide the last row and restore it. Delete and restore a bookmarked new post and check its text and bookmark |

See [reaction and reply states](artifacts/fix4/final/native/interactions/contact-1.jpg) and [the 26 nested actions](artifacts/fix4/final/secondary/contact.jpg).

## Discovery and backgrounds

| Control | Behavior | Browser check |
| --- | --- | --- |
| Inset card, including the inner square | Open Discover with Explore topics and Saved topics | Click the card and follow both choices |
| Right-side ellipses | Search Photography, Design, Nature or Travel, save or unsave a topic, or dismiss it | Open each menu, search all four, verify the corresponding post IDs, save, remove, dismiss and restore |
| Down arrow | Expand or collapse the lower glass panel. Explore all, review saved topics or restore dismissed topics | Toggle both ways, follow all options, check dismissal and Escape focus restoration |
| Gear | Open Choose a file, Checkerboard and Original wallpaper | Use mouse, arrow keys and Enter. Select a local image through the chooser and compare with drop and API renders. Resize with the menu open |
| Page drop | Replace the background with a local image or a muted looping video | Dispatch browser drag and drop events with real files. Inspect two moving frames and playback flags |
| B | Toggle checkerboard preview and restore prior media | Compare original, patterned canvas and video before and after toggling. Type B in search, writing, note, reply and location fields |
| Escape | Close a dialog, then an expanded topics panel, then clear a focused draft or search before restoring the wallpaper | Press repeatedly and check active focus, text, menu state and the underlying scene |
| Dialog close, outside click, Tab, Shift+Tab and arrows | Dismiss or navigate a popup from the mouse or keyboard | Click × and outside, use Tab in forms and arrow keys plus Enter for choices |
| `window.setAeroBackground` | Use an origin-clean image, canvas or video. Pass `null` to reset | Change a shared canvas, decode and cancel a pending image, use a parent-owned image and video and verify caller ownership. Time 240 calls over ten seconds, both with an open menu and while typing and posting |

See [right-side controls and checkerboard](artifacts/fix4/final/native/interactions/contact-2.jpg), [hover and press states](artifacts/fix4/final/pointer/states.png) and the [hit test of all 56 initial controls](artifacts/fix4/final/pointer/centres.json).

## How to locate the checks

- `tools/interaction.py` contains the navigation, reaction, topic, keyboard, layout and background cases. It uses the file and drop tests in `tools/fix1.py`.
- `tools/composer-test.py` exercises the editor and posting tools. `tools/edge-cases.py` checks scheduling, overflow, focus and resizing.
- `tools/secondary-test.py` follows menu actions, filters, queues, search and restoration.
- `tools/pointer-test.py` verifies every initial button and editor at its center and captures representative pointer states.
- `tools/host-test.py` uses a same-origin parent. `tools/active-video.py` exercises video under interaction, using `tools/stream.js` for timing.

