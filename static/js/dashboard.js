let riskChart, attendanceChart, currentPage=1, searchTimer;
const fmt = n => Number(n||0).toLocaleString('en-IN');
const pct = v => v===null || v===undefined ? 'No data' : `${Number(v).toFixed(1)}%`;
const esc = s => String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function badge(level){return `<span class="risk-badge risk-${level.toLowerCase()}">${level} risk</span>`}
function scoreCell(score,level){let color=level==='High'?'#e45e68':level==='Medium'?'#e7a23a':'#38b78a';return `<div class="score-wrap"><b>${score}</b><div class="score-bar"><span style="width:${score}%;background:${color}"></span></div></div>`}
async function loadOverview(){
 const res=await fetch('/api/overview'); if(!res.ok)throw new Error('Unable to load dashboard'); const d=await res.json();
 document.getElementById('totalStudents').textContent=fmt(d.total_students);
 document.getElementById('activeStudents').textContent=fmt(d.active_students);
 document.getElementById('highRisk').textContent=fmt(d.risk_distribution.High);
 document.getElementById('mediumRisk').textContent=fmt(d.risk_distribution.Medium);
 document.getElementById('lowRisk').textContent=fmt(d.risk_distribution.Low);
 document.getElementById('riskTotal').textContent=fmt(d.total_students);
 if(riskChart)riskChart.destroy();
 riskChart=new Chart(document.getElementById('riskChart'),{type:'doughnut',data:{labels:['High','Medium','Low'],datasets:[{data:[d.risk_distribution.High,d.risk_distribution.Medium,d.risk_distribution.Low],backgroundColor:['#e45e68','#e7a23a','#38b78a'],borderWidth:0,hoverOffset:5}]},options:{responsive:true,maintainAspectRatio:false,cutout:'76%',plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>`${c.label}: ${fmt(c.raw)} students`}}}}});
 if(attendanceChart)attendanceChart.destroy();
 attendanceChart=new Chart(document.getElementById('attendanceChart'),{type:'line',data:{labels:d.attendance_labels,datasets:[{label:'Attendance rate',data:d.attendance_values,borderColor:'#4c82ed',backgroundColor:'rgba(76,130,237,.10)',fill:true,tension:.35,pointRadius:3,pointHoverRadius:5,borderWidth:2}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{min:0,max:100,ticks:{callback:v=>v+'%',font:{size:9},color:'#9aa5b4'},grid:{color:'#f0f2f6'}},x:{ticks:{font:{size:9},color:'#9aa5b4'},grid:{display:false}}}}});
 document.getElementById('priorityBody').innerHTML=d.top_risk_students.length?d.top_risk_students.map(s=>`<tr><td><div class="student-name">${esc(s.name)}</div><div class="student-id">${esc(s.student_id)}</div></td><td>${scoreCell(s.score,'High')}</td><td><div class="signal-text">${s.reasons.map(esc).join(' · ')}</div></td><td><button class="icon-btn" onclick="openStudent('${esc(s.student_id)}')" aria-label="View student"><i class="bi bi-arrow-up-right"></i></button></td></tr>`).join(''):'<tr><td colspan="4" class="empty-cell">No priority students found.</td></tr>';
 const max=Math.max(1,...d.departments.map(x=>x.students));
 document.getElementById('departmentBars').innerHTML=d.departments.map(x=>`<div class="dept-row"><div class="dept-label"><span>${esc(x.name)}</span><b>${fmt(x.students)}</b></div><div class="dept-track"><span style="width:${x.students/max*100}%"></span></div></div>`).join('');
}
async function loadStudents(){
 const q=document.getElementById('searchInput').value;
 const risk=document.getElementById('riskFilter').value;
 const status=document.getElementById('statusFilter').value;
 const params=new URLSearchParams({q,risk,status,page:currentPage,per_page:15});
 const res=await fetch('/api/students?'+params); const d=await res.json();
 document.getElementById('resultCount').textContent=`${fmt(d.total)} results`;
 document.getElementById('pageInfo').textContent=`Page ${d.page} of ${d.pages}`;
 document.getElementById('prevPage').disabled=d.page<=1;
 document.getElementById('nextPage').disabled=d.page>=d.pages;
 document.getElementById('studentsBody').innerHTML=d.items.length?d.items.map(s=>`<tr>
 <td><div class="student-name">${esc(s.first_name)} ${esc(s.last_name)}</div><div class="student-id">${esc(s.student_id)}</div></td>
 <td><span class="status-badge status-${esc(s.status)}">${esc(s.status)}</span></td>
 <td>${pct(s.attendance_percentage)}</td><td>${pct(s.average_assessment_percentage)}</td><td>${fmt(s.total_lms_activities)}</td>
 <td>${badge(s.risk_level)} <div class="student-id">Score ${s.risk_score}/100</div></td>
 <td><button class="icon-btn" onclick="openStudent('${esc(s.student_id)}')" aria-label="Open profile"><i class="bi bi-chevron-right"></i></button></td></tr>`).join(''):'<tr><td colspan="7" class="empty-cell">No students match these filters.</td></tr>';
}
async function openStudent(id){
 const res=await fetch('/api/students/'+encodeURIComponent(id));
 if(!res.ok)return;
 const d=await res.json(),s=d.student;
 document.getElementById('modalName').textContent=s.name;
 document.getElementById('modalId').textContent=`${s.student_id} · ${s.email||'No email'} · ${s.status}`;
 const stats=[['Risk score',`${s.risk_score}/100`],['Attendance',pct(s.attendance)],['Assessment average',pct(s.assessment_average)],['LMS activities',fmt(s.lms_activities)]];
 const courseRows=d.courses.map(c=>`<tr><td>${esc(c.course_name)}</td><td>${esc(c.department)}</td><td>${esc(c.enrollment_status)}</td></tr>`).join('');
 const attendanceRows=d.attendance.map(a=>`<tr><td>${esc(a.attendance_date)}</td><td>${esc(a.course_name)}</td><td>${esc(a.attendance_status)}</td></tr>`).join('');
 const assessmentRows=d.assessments.map(a=>`<tr><td>${esc(a.assessment_name)}</td><td>${esc(a.assessment_date)}</td><td>${a.marks_obtained===null?'—':Number(a.marks_obtained).toFixed(1)+' / '+a.total_marks}</td><td>${esc(a.result_status)}</td></tr>`).join('');
 document.getElementById('modalBody').innerHTML=`
 <div class="d-flex align-items-center gap-2 mb-3">${badge(s.risk_level)} <span class="text-muted small">Risk indicator based on historical features</span></div>
 <div class="detail-grid">${stats.map(x=>`<div class="detail-stat"><small>${x[0]}</small><b>${x[1]}</b></div>`).join('')}</div>
 <div class="detail-section">Risk signals</div><div>${s.risk_reasons.map(r=>`<span class="reason-pill">${esc(r)}</span>`).join('')}</div>
 ${(s.attendance_data_missing||s.assessment_data_missing)?`<p class="small text-muted mt-2">Data quality note: ${s.attendance_data_missing?'Attendance history is missing. ':''}${s.assessment_data_missing?'Assessment history is missing.':''} Missing data is not scored as failure.</p>`:''}
 <div class="detail-section">Enrolled courses</div><div class="table-responsive"><table class="table"><thead><tr><th>COURSE</th><th>DEPARTMENT</th><th>STATUS</th></tr></thead><tbody>${courseRows||'<tr><td colspan="3">No course records.</td></tr>'}</tbody></table></div>
 <div class="detail-section">Recent attendance</div><div class="table-responsive"><table class="table"><thead><tr><th>DATE</th><th>COURSE</th><th>STATUS</th></tr></thead><tbody>${attendanceRows||'<tr><td colspan="3">No attendance records.</td></tr>'}</tbody></table></div>
 <div class="detail-section">Assessment history</div><div class="table-responsive"><table class="table"><thead><tr><th>ASSESSMENT</th><th>DATE</th><th>MARKS</th><th>STATUS</th></tr></thead><tbody>${assessmentRows||'<tr><td colspan="4">No assessment records.</td></tr>'}</tbody></table></div>`;
 bootstrap.Modal.getOrCreateInstance(document.getElementById('studentModal')).show();
}
document.getElementById('searchInput').addEventListener('input',()=>{clearTimeout(searchTimer);searchTimer=setTimeout(()=>{currentPage=1;loadStudents()},250)});
['riskFilter','statusFilter'].forEach(id=>document.getElementById(id).addEventListener('change',()=>{currentPage=1;loadStudents()}));
document.getElementById('prevPage').addEventListener('click',()=>{if(currentPage>1){currentPage--;loadStudents()}});
document.getElementById('nextPage').addEventListener('click',()=>{currentPage++;loadStudents()});
document.querySelectorAll('.side-link').forEach(a=>a.addEventListener('click',()=>{document.querySelectorAll('.side-link').forEach(x=>x.classList.remove('active'));a.classList.add('active')}));
(async()=>{try{await loadOverview();await loadStudents()}catch(e){console.error(e);document.getElementById('priorityBody').innerHTML='<tr><td colspan="4" class="empty-cell">Dashboard data could not be loaded. Check the server logs.</td></tr>'}})();
