function revealRecord(){
 const entry=document.getElementById(location.hash.slice(1));
 if(!entry || !entry.matches('details')) return;
 for(let node=entry;node;node=node.parentElement) if(node.matches('details')) node.open=true;
 entry.scrollIntoView();
 entry.querySelector('summary').focus({preventScroll:true});
}
addEventListener('hashchange',revealRecord);
revealRecord();