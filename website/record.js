const filters = document.querySelector('.jump');
const links = [...filters.querySelectorAll('a')];
const groups = [...document.querySelectorAll('.recipient-group')];
const browse = document.getElementById('browse');
const collapse = filters.querySelector('button');
links[0].hidden = collapse.hidden = false;
browse.tabIndex = -1;

function displayGroup() {
  const target = document.getElementById(location.hash.slice(1));
  if (target === browse) return;
  const selected = target?.closest('.recipient-group');
  const key = selected?.querySelector('h2').id || 'all';
  for (const group of groups) group.hidden = !!selected && group !== selected;
  for (const link of links) {
    if (link.hash === '#' + key) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  }
  if (target?.matches('details')) {
    for (let node = target; node; node = node.parentElement) {
      if (node.matches('details')) node.open = true;
    }
    target.scrollIntoView();
    target.querySelector('summary').focus({preventScroll:true});
  } else if (target) {
    browse.scrollIntoView();
  }
}

filters.addEventListener('click', event => {
  const link = event.target.closest('a');
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  if (location.hash !== link.hash) history.pushState(null, '', link.hash);
  displayGroup();
});

for (const group of groups) {
  group.querySelector('a[href="#browse"]').addEventListener('click', event => {
    event.preventDefault();
    browse.scrollIntoView();
    filters.querySelector('[aria-current]').focus({preventScroll:true});
  });
}
collapse.addEventListener('click', () => {
  for (const entry of document.querySelectorAll('.recipient-group details[open]')) entry.open = false;
  if (location.hash.match(/^#(org|record)/)) {
    history.replaceState(null, '', filters.querySelector('[aria-current]').hash);
  }
});
addEventListener('hashchange', displayGroup);
displayGroup();
