// Classic script, loaded in <head>: turns the query string into <html> classes before the
// first paint. Works from file:// too (the CSS fallback needs no modules).
//   ?bg=checker   checkerboard instead of the wallpaper
//   ?glass=css    force the CSS fallback
//   ?theme=dark   dark variant (default is light, which matches the reference)
(function () {
  var q = new URLSearchParams(location.search);
  var c = document.documentElement.classList;
  if (q.get('bg') === 'checker') c.add('bg-checker');
  if (q.get('glass') === 'css') c.add('glass-css');
  if (q.get('theme') === 'dark') c.add('theme-dark');
  if (q.get('debug') === 'bgonly') c.add('debug-bgonly'); // test: background pass only
  if (q.get('debug') === 'nocorner') c.add('debug-nocorner'); // test (fits): no corner bloom, no corner light
  if (q.get('debug') === 'nodof') c.add('debug-nodof');       // test: wallpaper plate without its depth of field
  if (q.get('debug') === 'noflarestar') c.add('debug-noflarestar'); // test (fits): base shot without the flare star
})();
