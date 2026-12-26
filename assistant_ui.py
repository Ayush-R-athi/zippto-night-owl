"""Streamlit shell for the optional hybrid service and separate offline lookup."""
import streamlit as st
import time

from ask_data import EXAMPLES, answer
from hybrid import groq, screen
from conversation import respond, social, remember

STARTERS = list(EXAMPLES) + [
    'Compare Bengaluru and Mumbai on demand, margin per delivery, break-even gap and forecast.',
    'What if night orders increase by 15%?',
    'Why pause expansion?',
    'What insights can you give me?',
    'How reliable is the four-week forecast?',
    'What did the data quality checks catch?',
]


def configured_key():
    try:
        if st.secrets.get('LLM_FREE_PLAN_CONFIRMED') is True:
            key = st.secrets.get('LLM_API_KEY')
            if isinstance(key, str) and key.strip():
                return key.strip()
    except Exception:
        pass
    return None


def show_turn(turn):
    st.chat_message('user').text(turn['question'])
    with st.chat_message('assistant'):
        if 'message' in turn:
            if turn.get('kind')=='general':
                st.caption('General model knowledge · independent of the project evidence')
            st.text(turn['message'])
            return
        if 'offline' in turn:
            st.markdown(turn['offline'])
            if turn.get('notice'):
                st.info(turn['notice'])
            return
        if 'error' in turn:
            st.warning(turn['error'])
            return
        heading = {'overview':'Network overview','scenario':'Hypothetical calculation','decision':'Evidence and recommendation'}.get(turn.get('kind'),'Project evidence')
        heading={'day_night':'Day versus night','hourly':'Hourly economics','closure':'Operating hours','markets':'City comparison','break_even':'Static break-even','future':'What the evidence can support','forecast':'Historical demand forecast','capabilities':'Night Owl capabilities','prediction':'Model feasibility','fields':'Available fields','requirements':'Additional data'}.get(turn.get('kind'),heading)
        st.markdown('**'+heading+'**')
        if turn.get('window'):
            st.caption(turn['window'])
        if turn.get('education'):
            st.caption('General model knowledge')
            st.text(turn['education'])
            st.caption('Verified project results')
        if turn.get('lead'):
            st.write(turn['lead'])
        for claim in turn['claims']:
            st.write(claim['text'])
            if turn.get('kind') in ('prediction','capabilities','fields','requirements'):
                st.caption('Capability registry · '+str(len(claim['refs']))+' reviewed entries · sources below')
                continue
            st.caption(' · '.join(
                ref+' '+(turn['docs'][int(ref[1:])-1].citation if ref.startswith('D')
                         else turn['facts'][int(ref[1:])-1].display())
                for ref in claim['refs']))
        if turn.get('next'):
            st.caption(turn['next'])
        if 'explanation' in turn:
            label = 'AI-selected verified explanation' if turn['explanation'].get('selected') else 'AI interpretation'
            st.caption(label+' / '+', '.join(turn['explanation']['refs']))
            st.text(turn['explanation']['text'])
        if 'notice' in turn:
            st.info(turn['notice'])
        if turn['facts']:
            st.markdown('**Evidence**')
            st.dataframe([{'ID':f'F{i}', 'Metric and value':f.display(), 'Window':f.period}
                          for i,f in enumerate(turn['facts'],1)], hide_index=True, width='stretch')
            with st.expander('Methodology · metric definitions'):
                for definition in dict.fromkeys(f.definition for f in turn['facts']):
                    st.write(definition)
        with st.expander('Sources · retrieved evidence'):
            if turn.get('method'):
                st.write(turn['method'])
            for i,d in enumerate(turn['docs'],1):
                st.markdown(f'**D{i} · {d.citation}**')
                st.caption(f'Source version · {d.version[:12]}')
                st.text(d.text)
            for i,f in enumerate(turn['facts'],1):
                st.caption(f'F{i} · {f.source}')
        if turn['facts']:
            st.markdown('**Limitations**')
            for note in dict.fromkeys(f.limitation for f in turn['facts']):
                st.caption(note)
        elif not turn.get('window'):
            st.caption('Project documentation · launch 28 Sep–22 Nov 2026 IST. Check the source for exceptions.')


def render_chat():
    st.markdown("### Ask-the-Data")
    key = configured_key()
    if key:
        st.caption('AI-powered analytical assistant · Groq GPT-OSS 20B · answers may be wrong.')
        st.info('Questions, recent context and public evidence go to Groq. Never enter private information '
                'or credentials. Free limits apply. Some questions need several calls.')
    else:
        st.warning('AI unavailable. Local financial tools and dataset guidance remain available alongside the offline '
                   'lookup with limited wording and no conversational AI.')
    history = st.session_state.setdefault('night_history', [])
    summary = st.session_state.setdefault('night_summary', {})
    st.caption('Only this session remembers context. Older turns are summarized after 12 messages. Refreshing starts a new chat.')
    example = st.selectbox('Starter question', STARTERS if key else EXAMPLES)
    left, middle, right = st.columns(3)
    use_example = left.button('Ask example', type='primary')
    provider_state=st.session_state.setdefault('night_provider',{})
    retry=help_click=False
    if history and history[-1].get('retry'):
        wait=history[-1].get('retry_at',0)-time.time()
        if wait>0:
            middle.caption(f'Check again in {int(wait)+1} s')
            middle.button('Check availability')
        else:
            retry=middle.button('Retry')
    else:
        help_click=middle.button('Capabilities')
    if right.button('Clear chat'):
        history.clear()
        summary.clear()
        st.rerun()
    prompt = st.chat_input('Ask about the Night Owl evidence', max_chars=500)
    if retry or prompt or use_example or help_click:
        q = 'What can you do with this data?' if help_click else history[-1]['question'] if retry else example if use_example else prompt
        if not screen(q):
            st.warning('Use a short public analytics question without sensitive details or code.')
            for turn in history:
                show_turn(turn)
            return
        from finance import parse
        from conversation import ALIASES
        local=parse(q.lower(),summary,ALIASES)
        import capabilities
        offline=''
        if not key and not local and not capabilities.resolve(q.lower(),summary):
            try:
                from retrieval import verify
                verify()
                offline=answer(q)
            except (OSError,ValueError,KeyError):
                offline=''
        if 'Source ·' not in offline:
            if retry:
                history.pop()
            with st.spinner('Checking the question, sources and calculations…'):
                turn = respond(q, history, (lambda prompt, data: groq(key, prompt, data)) if key else None, summary, provider_state)
        else:
            if 'forecast' in q.lower() or 'next week' in q.lower():
                offline=capabilities.HISTORY+'\n\n'+offline
            turn={'question':q,'offline':offline}
        history.append(turn)
        remember(summary, turn)
        del history[:-12]
        if key and ('error' in turn or retry):
            st.rerun()
    for turn in history:
        show_turn(turn)
