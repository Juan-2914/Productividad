// Pega esto en Extensiones > Apps Script de tu hoja de Google y publícalo como Aplicación web.
function doPost(e){
  var d=JSON.parse(e.postData.contents), ss=SpreadsheetApp.getActiveSpreadsheet();
  if(d.accion=='calendario')return calendario(d);
  function hoja(n){return ss.getSheetByName(n)||ss.insertSheet(n);}
  function escribir(n,filas){var s=hoja(n);s.clear();if(filas.length)s.getRange(1,1,filas.length,filas[0].length).setValues(filas);}
  escribir('Transacciones',[['Fecha','Tipo','Categoría','Importe','Descripción','Mes']].concat(
    d.tx.map(function(t){return [t.f,t.t=='G'?'Gasto':'Ingreso',t.c,t.m,t.d,t.f.slice(0,7)];})));
  var p=[['Tipo','Categoría','Previsto mensual'],['Saldo inicial','',d.saldo]];
  Object.keys(d.g).forEach(function(k){p.push(['Gasto',k,d.g[k]]);});
  Object.keys(d.i).forEach(function(k){p.push(['Ingreso',k,d.i[k]]);});
  escribir('Presupuesto',p);
  escribir('Horario',[['Hora','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo']].concat(d.h));
  escribir('Metas',[['Categoría','Meta','Frecuencia','Horario','Estado','Meta semanal','Notas']].concat((d.m||[]).map(function(x){return [x.c,x.m,x.q,x.b,x.e,x.s,x.n];})));
  escribir('Horario vacaciones',[['Hora','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo']].concat(d.v||[]));
  escribir('Ver y leer',[['Título','Tipo','Estado','Progreso','Nota']].concat((d.med||[]).map(function(x){return [x.t,x.k=='l'?'Libro':'Serie/Película',x.e,x.p||'',x.n||''];})));
  escribir('Cronograma',[['Semana','Fechas','Enfoque','Repaso académico','Búsqueda laboral y deporte','Hábitos y metas','Familia y vida social','Estado']].concat((d.cr||[]).map(function(w){return [w.n,w.f,w.z,w.a,w.b,w.c,w.d,w.st];})));
  escribir('Fechas clave',[['Categoría','Evento','Fechas','Semana','Para quién','Acción','Prioridad','Estado']].concat((d.ev||[]).map(function(x){return [x.c,x.t,x.f,x.w,x.p,x.a,x.pr,x.st];})));
  var j=JSON.stringify(d),trozos=[];
  for(var i=0;i<j.length;i+=40000)trozos.push([j.substr(i,40000)]);
  escribir('Backup',trozos);
  return ContentService.createTextOutput('ok');
}
function doGet(){
  var s=SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Backup'),t='{}';
  if(s&&s.getLastRow()>0)t=s.getRange(1,1,s.getLastRow(),1).getValues().map(function(r){return r[0];}).join('');
  return ContentService.createTextOutput(t).setMimeType(ContentService.MimeType.JSON);
}

function calendario(d){
  var cal=CalendarApp.getDefaultCalendar(),C=CalendarApp.Weekday,W=[C.MONDAY,C.TUESDAY,C.WEDNESDAY,C.THURSDAY,C.FRIDAY,C.SATURDAY,C.SUNDAY];
  cal.getEvents(new Date('2026-12-01T00:00:00'),new Date('2027-03-01T00:00:00'),{search:'[MiPanel]'}).forEach(function(v){try{v.getEventSeries().deleteEventSeries();}catch(x){}});
  d.ev.forEach(function(e){
    var r=CalendarApp.newRecurrence().addWeeklyRule().onlyOnWeekdays(e.d.map(function(i){return W[i];})).until(new Date(d.fin+'T23:59:00'));
    var s=cal.createEventSeries(e.t,new Date(e.f+'T'+e.a+':00'),new Date(e.f+'T'+e.b+':00'),r,{description:e.n});
    s.removeAllReminders();s.addPopupReminder(e.r||10);
  });
  return ContentService.createTextOutput('ok');
}
