/* AC-ZH-CN: labels sourced from stock content, rendered only in Simplified Chinese. */
(function (dict, win) {
    'use strict';
    var words = {
        'Heavy Fog': '浓雾', 'Light Fog': '薄雾', 'Clear': '晴朗', 'Mid Clear': '晴间多云',
        'Light Clouds': '少云', 'Mid Clouds': '多云', 'Heavy Clouds': '阴天',
        'Practice 0 mins': '练习：0 分钟', 'None Points': '不计积分'
    };
    Object.keys(words).forEach(function (key) {dict[key] = words[key];});
    if (!win || !win.document) return;
    var doc=win.document, lang=null, armed=false, pending=false;
    var stock={
        beach:['Beach','海滩'], hangar:['Hangar','机库'], industrial:['Industrial','工业区'],
        showroom:['Showroom','展厅'], studio_white:['Showroom White','纯白摄影棚']
    };
    function refresh() {
        pending=false;
        if (!win.jQuery) return;
        var enabled=lang===null ? (' '+doc.documentElement.className+' ').indexOf(' language_chs ')!==-1 : lang==='chs';
        var nodes=doc.querySelectorAll('.showrooms .showroomlist .item');
        for(var i=0;i<nodes.length;i++){
            var e=nodes[i], id=String(win.jQuery(e).data('id')||'').toLowerCase(), pair=stock[id];
            if(!Object.prototype.hasOwnProperty.call(stock,id)||e.childNodes.length!==1||e.childNodes[0].nodeType!==3) continue;
            var t=e.childNodes[0];
            if(enabled&&t.nodeValue===pair[0]) t.nodeValue=pair[1];
            else if(!enabled&&t.nodeValue===pair[1]) t.nodeValue=pair[0];
        }
    }
    function queue(){
        if(!pending){pending=true;win.setTimeout(refresh,24);}
    }
    function bind(){
        if(!armed&&win.jQuery){
            win.jQuery(doc).on('languageChanged.acZhContent',function (_,newLanguage) {lang=newLanguage;queue();});
            armed=true;
        }
    }
    function boot(){
        bind();
        if(win.MutationObserver){
            var obs=new win.MutationObserver(function(){bind();queue();});
            obs.observe(doc.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['class']});
        }
        queue();
    }
    if(doc.readyState==='loading') doc.addEventListener('DOMContentLoaded',boot,false);
    else boot();
})(chs,typeof window==='undefined'?null:window);