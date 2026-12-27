(function(){var K='br_consent',ID='zyfmf94sx1';
function get(){try{return localStorage.getItem(K)}catch(e){return null}}
function put(v){try{localStorage.setItem(K,v)}catch(e){}}
function load(){if(window.__brClarity)return;window.__brClarity=1;(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src='https://www.clarity.ms/tag/'+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,'clarity','script',ID);window.clarity('consent')}
function clear(){document.cookie.split(';').forEach(function(c){var n=c.split('=')[0].trim();if(/^(_clck|_clsk|CLID|ANONCHK|MR|MUID|SM)$/.test(n)){document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/;domain=.'+location.hostname.replace(/^www\./,'')}})}
function bar(){if(document.getElementById('cookiebar'))return;var d=document.createElement('div');d.id='cookiebar';d.className='cookie';d.setAttribute('role','dialog');d.setAttribute('aria-label','Cookies');
d.innerHTML='<p>Can we use cookies to see how people use this site? It helps us make it easier to use. We never record what you type into our forms. <a href="/privacy/#cookies">More about cookies</a></p><div class="cb"><button type="button" class="yes">Accept</button><button type="button" class="no">Decline</button></div>';
d.querySelector('.yes').onclick=function(){put('granted');d.remove();load()};
d.querySelector('.no').onclick=function(){var was=get()==='granted';put('denied');d.remove();clear();if(was)location.reload()};
document.body.appendChild(d)}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-cookies]');if(a){e.preventDefault();bar()}});
var v=get();if(v==='granted')load();else if(v!=='denied')bar()})();
