import json, sys, os
f = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else 'all'
with open(f, errors='replace') as fh:
    for line in fh:
        try: o = json.loads(line)
        except Exception: continue
        t = o.get('type'); p = o.get('payload') or {}
        if t == 'event_msg' and p.get('type') == 'user_message':
            print('\n######## USER ########\n' + (p.get('message') or ''))
        elif t == 'event_msg' and p.get('type') == 'agent_message' and mode in ('all', 'agent'):
            print('\n######## AGENT ########\n' + (p.get('message') or ''))
        elif t == 'response_item' and p.get('type') == 'function_call' and mode == 'all':
            a = p.get('arguments') or ''
            print('\n---- call %s: %s' % (p.get('name'), a[:1500]))
