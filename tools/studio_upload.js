// 유튜브 스튜디오 탭에서 javascript_tool로 실행하는 업로드 도우미.
// 1) __ytLoad(videoUrl, name): 영상 파일을 받아 업로드 창의 파일 입력에 넣는다.
//    스튜디오 보안 정책(CSP)이 외부 fetch를 막으면 __ytRelay(relayUrl)로 우회:
//    GitHub Pages의 relay 페이지를 팝업으로 열고, 그 페이지가 영상을 받아 postMessage로 넘겨준다.
// 2) __ytStatus(): 진행 상태 확인.
window.__yt = window.__yt || {};
window.__ytInject = (file) => {
  const input = (document.querySelector('ytcp-uploads-dialog input[type=file]') || document.querySelector('input[type=file]'));
  if (!input) return 'no file input: 먼저 만들기 > 동영상 업로드 창을 여세요';
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  input.dispatchEvent(new Event('change', { bubbles: true }));
  window.__yt.state = 'injected ' + file.name + ' ' + file.size;
  return window.__yt.state;
};
window.__ytLoad = async (url, name) => {
  try {
    const r = await fetch(url);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const b = await r.blob();
    return window.__ytInject(new File([b], name, { type: 'video/mp4' }));
  } catch (e) {
    window.__yt.state = 'fetch failed: ' + e.message;
    return window.__yt.state;
  }
};
window.__ytRelay = (relayUrl) => {
  window.__yt.state = 'waiting relay';
  window.addEventListener('message', (ev) => {
    if (!String(ev.origin).endsWith('.github.io')) return;
    if (ev.data && ev.data.file) window.__ytInject(ev.data.file);
    else if (ev.data && ev.data.error) window.__yt.state = 'relay error: ' + ev.data.error;
  }, { once: false });
  window.open(relayUrl, 'yt_relay', 'width=420,height=200');
  return window.__yt.state;
};
window.__ytStatus = () => window.__yt.state || 'idle';
'loaded';
