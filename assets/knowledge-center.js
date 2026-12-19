(() => {
  const form = document.querySelector('.kh-search');
  if (!form) return;
  const input = form.querySelector('input');
  const results = document.querySelector('.kh-results');
  const count = results.querySelector('h2');
  const list = results.querySelector('ul');
  const paths = document.querySelector('.knowledge-paths');
  const sections = document.querySelectorAll('.knowledge-guides,.knowledge-library,#gauss-news,main > .prose');
  const links = [...document.querySelectorAll('.library-topics a')];
  const topics = [...document.querySelectorAll('.library-topic')];
  const select = document.querySelector('.kh-browser select');
  const locale = document.documentElement.lang.split('-')[0];
  const plain = s => s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase()
    .replace(/carburis/g,'carburiz').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const entries = [];
  function add(a, title, category, keywords = '') {
    entries.push({a, title, category, name:plain(title), text:plain([title,category,keywords].join(' '))});
  }
  document.querySelectorAll('.knowledge-guides .article-card').forEach(a => {
    add(a,a.querySelector('h3').textContent,document.getElementById('guides-title').textContent,
        a.textContent + ' ' + a.dataset.keywords + ' ' + a.dataset.category + ' ' + a.getAttribute('href').split('/').slice(-2,-1));
  });
  topics.forEach(t => t.querySelectorAll('li').forEach(row => {
    const a = row.querySelector('a');
    add(a,a.textContent,t.querySelector('h3').textContent,row.dataset.keywords);
  }));
  document.querySelectorAll('#gauss-news li a,main > .prose li a').forEach(a => {
    add(a,a.textContent,a.closest('section').querySelector('h2').textContent,a.closest('li').textContent);
  });
  function showTopic(id) {
    const active = topics.find(t => t.id === id) || topics[0];
    topics.forEach(t => t.hidden = t !== active);
    links.forEach(a => a.setAttribute('aria-current',String(a.hash === '#' + active.id)));
    select.value = active.id;
  }
  function filter() {
    const query = input.value.trim();
    const words = plain(query).split(' ').filter(Boolean);
    results.hidden = !query;
    paths.classList.toggle('kh-inactive',!!query);
    sections.forEach(el => el.hidden = !!query);
    list.replaceChildren();
    if (!query) return;
    const hits = entries.filter(e => words.length && words.every(w => ['cp','kn','tus','sat','mes'].includes(w) ? e.text.split(' ').includes(w) : e.text.includes(w)));
    const score = e => words.reduce((sum,w) => sum + Number(e.name.includes(w)),0);
    hits.sort((a,b) => score(b)-score(a));
    const n = hits.length;
    count.textContent = locale === 'zh' ? n+' 条搜索结果' : n + (locale === 'es' ? ' resultado' : ' result') + (n===1?'':'s');
    results.querySelector('.kh-hint').hidden = !!n;
    hits.forEach(e => {
      const li = document.createElement('li');
      const a = document.createElement('a');
      const small = document.createElement('small');
      a.href = e.a.href;
      small.textContent = e.category;
      a.append(small,e.title);
      li.append(a);
      list.append(li);
    });
  }
  function update() {
    const url = new URL(location.href);
    const q = input.value.trim();
    if (q) url.searchParams.set('q',q);
    else url.searchParams.delete('q');
    url.hash = '';
    history.replaceState(null,'',url);
    filter();
  }
  function submit() {
    update();
    if (!input.value.trim()) return input.focus();
    count.focus({preventScroll:true});
    results.scrollIntoView({block:'start'});
  }
  form.addEventListener('submit',e => {e.preventDefault();submit()});
  input.addEventListener('input',update);
  form.querySelectorAll('.kh-terms button').forEach(b => b.addEventListener('click',() => {
    input.value = b.textContent;
    submit();
  }));
  results.querySelector('button').addEventListener('click',() => {
    input.value = '';
    update();
    input.focus({preventScroll:true});
    form.scrollIntoView({block:'center'});
  });
  select.addEventListener('change',() => {
    showTopic(select.value);
    history.pushState(null,'','#'+select.value);
  });
  links.forEach(a => a.addEventListener('click',e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    showTopic(a.hash.slice(1));
    if (location.hash!==a.hash) history.pushState(null,'',a.hash);
  }));
  function restore() {
    input.value = new URLSearchParams(location.search).get('q') || '';
    showTopic(location.hash.slice(1));
    filter();
  }
  form.hidden = false;
  select.hidden = false;
  select.parentElement.classList.add('kh-ready');
  window.addEventListener('popstate',restore);
  window.addEventListener('hashchange',restore);
  restore();
})();
