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
with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
    f.write('name\tsetup\troute\tframes\tmash\tproof\tnote\n')
    for r in rows:
        assert len(r) == 7
        f.write('\t'.join(r) + '\n')
print(len(rows))
