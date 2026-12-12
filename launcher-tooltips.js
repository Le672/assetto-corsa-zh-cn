/* AC-ZH-CN: scoped literal tooltip and placeholder labels (ES5 / original CEF). */
(function(root){
    'use strict';
    if(typeof window === 'undefined' || !window.document) return;
    var d=window.document, enabled=null, queued=0, bound=false;
    var labels={"Car upgrades":"车辆升级","Click to modify your personal profile":"点击编辑个人资料","Disable filtering and show all cars":"清除筛选，显示全部车辆","Display help dialog":"打开帮助","Double click to zoom out":"双击缩小","Full-text search through available cars":"按关键词搜索可用车辆","Full-text search through available tracks":"按关键词搜索可用赛道","Include empty servers in the list":"显示空服务器","Include full servers in the list":"显示已满员的服务器","Include locked servers in the list":"显示需要密码的服务器","Only display servers in booking mode":"仅显示需要预订的服务器","Only display servers that don't require booking":"仅显示不需预订的服务器","Only display servers you have joined recently":"仅显示最近加入过的服务器","Only display servers you have the content for":"仅显示本机已安装所需车辆和赛道的服务器","Ping servers":"测量服务器延迟","Refresh server list":"刷新服务器列表","Restart series":"重新开始本系列赛","Search in server list":"搜索服务器列表","Search through available events":"搜索可用赛事","Select a brand":"选择品牌","Select a country":"选择国家或地区","Select a descriptive tag":"按标签筛选","Select a livery":"选择涂装","Select an upgraded version of this car":"选择这辆车的升级版本","Select car and remain on current screen":"选择车辆并留在本页","Select the showroom to use":"选择展厅","Show drag race events":"显示直线加速赛事","Show drift events":"显示漂移赛事","Show full race weekend events":"显示完整赛事周末","Show quickrace events":"显示快速单场赛事","Show test drive events":"显示试驾活动","Show time attack events":"显示计时挑战","Sort alphabetically":"按名称排序","Sort by number of clients":"按在线人数排序","Sort by ping value":"按延迟排序","Start a session with this car":"使用这辆车开始本节","Upgrades":"升级选项","View and edit your profile":"查看或编辑个人资料","View car in showroom":"在展厅查看车辆","View car specs, customization, showroom, etc":"查看车辆规格、涂装和展厅","View series introduction":"查看系列赛介绍","triple-screen setups: set to the width of central screen":"三屏设置：填写中间屏幕的宽度","Enter server password ...":"输入服务器密码…","NE":"东北","NW":"西北","SE":"东南","SW":"西南","No limit":"不限制","Skip":"跳过"};
    var attr=['title','placeholder'];
    var marker=['data-aczh-title','data-aczh-placeholder'];

    function active(){
        if(enabled !== null) return enabled;
        return (' '+String(d.documentElement.className||'')+' ').indexOf(' language_chs ')!==-1;
    }
    function refreshLabels(){
        queued=0;
        var isZh=active(), nodes=d.querySelectorAll('[title],[placeholder],[data-aczh-title],[data-aczh-placeholder]');
        for(var i=0;i<nodes.length;i++){
            for(var j=0;j<attr.length;j++){
                var e=nodes[i], name=attr[j], key=marker[j], value=e.getAttribute(name), previous=e.getAttribute(key);
                if(!isZh){
                    if(previous!==null){
                        if(value===labels[previous]) e.setAttribute(name,previous);
                        e.removeAttribute(key);
                    }
                } else if(value && Object.prototype.hasOwnProperty.call(labels,value)){
                    e.setAttribute(key,value);
                    e.setAttribute(name,labels[value]);
                }
            }
        }
    }
    function schedule(){
        if(queued) return;
        queued=window.setTimeout(refreshLabels,24);
    }
    function bind(){
        if(!bound && typeof window.jQuery==='function'){
            bound=true;
            window.jQuery(d).on('languageChanged.acZhLabels',function(_,language){
                enabled=language==='chs';
                schedule();
            });
        }
    }
    function boot(){
        bind();
        if(window.MutationObserver){
            var observer=new window.MutationObserver(function(records){
                bind();
                for(var i=0;i<records.length;i++){
                    var r=records[i];
                    if(r.type==='childList' || r.attributeName!=='class' || r.target===d.documentElement){
                        schedule();return;
                    }
                }
            });
            observer.observe(d.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['title','placeholder','class']});
        }
        schedule();
    }
    if(root && typeof root==='object'){
        var direct=['NE','NW','SE','SW','No limit','Skip'];
        for(var i=0;i<direct.length;i++)root[direct[i]]=labels[direct[i]];
    }
    if(d.readyState==='loading') d.addEventListener('DOMContentLoaded',boot,false);
    else boot();
})(typeof chs==='object'?chs:null);
