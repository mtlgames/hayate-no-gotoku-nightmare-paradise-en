import sys
D = lambda n, step='8 down;24 -': ';'.join([step] * n)
OPEN = '10 down;30 -;10 down;30 -;10 down;30 -;10 circle;300 -'
rows = []
for b in range(0, 7):
    # a dream's item/keyword tables load only on entering it: book N from a dream script (sce:96, as items_bookN)
    # with tab:5N swapping the table load (book:N alone shows the real world's table, data 0050)
    setup, pre = ((f'fast,sce:96,book:{b},tab:{50 + b},items', '320 -;10 start;120 -;') if b
                  else ('sce:87,items', '200 -;10 start;120 -;'))
    rows.append((f'cov_items_b{b}', setup, pre + '10 circle;180 -;' + D(90, '8 down;40 -'),
                 '30', '0', '', f'scroll the item list of book {b}: every name + description'))
    rows.append((f'cov_kw_b{b}', setup, pre + '10 down;20 -;10 circle;180 -;' + D(90, '8 down;40 -'),
                 '30', '0', '', f'scroll the keyword list of book {b}'))
voice = OPEN + ';10 up;60 -;10 circle;240 -;10 circle;120 -;' + ';'.join([D(52) + ';10 rtrigger;90 -'] * 9)
rows.append(('cov_voice', 'extras', voice, '30', '0', '', 'voice list: every line of every character (right = next character)'))
rows.append(('cov_bgm', 'extras', OPEN + ';10 up;60 -;10 circle;240 -;10 down;30 -;10 circle;120 -;' + D(60), '30', '0', '', 'BGM list scrolled'))
rows.append(('cov_story', 'extras', OPEN + ';10 down;60 -;10 circle;240 -;' + D(20), '30', '0', '', 'story book list scrolled'))
rows.append(('cov_anime', 'extras', OPEN + ';10 down;60 -;10 down;60 -;10 circle;240 -;' + D(30), '30', '0', '', 'animation list scrolled'))
rows.append(('cov_cg', 'extras', OPEN + ';10 circle;240 -;' + D(40) + ';' + D(20, '8 right;24 -'), '30', '0', '', 'CG list scrolled'))
W = lambda key, n=1, wait=60: ';'.join([f'10 {key};{wait} -'] * n)
# options from the title: each row's description (d0043-3), Skip Mode set to All (its second description)
rows.append(('cov_options', 'title', '10 down;30 -;10 down;30 -;10 circle;240 -;' + W('down', 4) + ';' + W('right')
             + ';' + W('down', 3) + ';' + W('left'), '30', '0', '', 'options: every row description, skip mode All'))
# story gallery: a 3x2 grid of books (d0059-4/5 per book)
rows.append(('cov_story_grid', 'extras', OPEN + ';10 down;60 -;10 circle;240 -;' + W('right', 2) + ';' + W('down')
             + ';' + W('left', 2), '30', '0', '', 'story gallery: cursor over all six books'))
# animation gallery: every animation of every character (R = next character)
rows.append(('cov_anime_all', 'extras', OPEN + ';10 down;60 -;10 down;60 -;10 circle;240 -;'
             + ';'.join([W('down', 8, 40) + ';10 rtrigger;90 -'] * 7), '30', '0', '', 'animation gallery: all characters'))
for c, name in ((5, 'ayumu'), (6, 'mikage')):   # one character's voice list (cov_voice walks all, slowly)
    rows.append((f'cov_voice_{name}', 'extras', OPEN + ';10 up;60 -;10 circle;240 -;10 circle;120 -;'
                 + ';'.join(['10 rtrigger;90 -'] * c) + ';' + D(52), '30', '0', '', f'voice list of character {c}'))
rows.append(('cov_bgm_all', 'extras', OPEN + ';10 up;60 -;10 circle;240 -;10 down;30 -;10 circle;120 -;20 triangle;240 -;20 triangle;240 -',
             '30', '0', '', 'BGM list: Play All (d0058-12 004, 13 003)'))
# keyword list with no keyword owned (cmn5 009), as pause_items_none
rows.append(('cov_kw_none', 'fast,sce:96,book:1,tab:51', '320 -;10 start;120 -;10 down;20 -;10 circle;180 -', '30',
             '0', '', 'dream pause > keywords with none owned (only dreams have the keyword list)'))
for key in ('start', 'select'):   # the story viewer's pause menu (d0022-8 008 Back to Select): wait out the typing
    rows.append((f'cov_storyplay_{key}', 'extras', OPEN + ';10 down;60 -;10 circle;240 -;10 circle;240 -;'
                 f'10 circle;400 -;10 circle;200 -;30 {key};300 -;' + W('down', 7), '30', '0', '',
                 f'story viewer: {key} menu, every row'))
# real-world room select: hover every room (names cmn5 016-023)
rows.append(('cov_rooms', 'sce:89,premash:15600', '20 -;10 square;100 -;' + W('up') + ';' + W('left', 2) + ';'
             + W('up') + ';' + W('right', 2) + ';' + W('down', 2) + ';' + W('left', 2), '30', '0', '',
             'room select: cursor over every room'))
with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
    f.write('name\tsetup\troute\tframes\tmash\tproof\tnote\n')
    for r in rows:
        assert len(r) == 7
        f.write('\t'.join(r) + '\n')
print(len(rows))
