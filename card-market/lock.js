/* CARD MARKET — hanatore public copy: friend/guest access.
   #k= なしで開いてもロック画面を出さず、そのまま閲覧できます。
   在庫・購入・メモ・会計などの個人データは各端末のブラウザ（localStorage）にのみ保存され、
   サーバーやほかの人の画面には共有されません。本人限定ロック付きの版は個人リポジトリ側にそのまま残しています。 */
(function(){
  window.CM_STATIC = true;
  document.documentElement.classList.add('cm-unlocked');
})();
