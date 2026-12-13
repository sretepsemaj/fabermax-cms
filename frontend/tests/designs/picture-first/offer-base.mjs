// Frozen successful routing/mapping from e3a32c75a90a1b8bc173a2293704cd119266ed07.
// This reference deliberately imports only the unchanged drawing dependencies, not
// candidate site.ts, sections.ts or capability data. Failure diagnostics are not its oracle.
import {fromCms,featuredPieces} from '../../../src/designs/picture-first/cms.ts';
import {renderHome} from '../../../src/designs/picture-first/templates/home/index.ts';
import {homePhotos} from '../../../src/designs/picture-first/home-photos.ts';
import {renderMediaCategory,renderMediaIndex,renderMediaPiece} from '../../../src/designs/picture-first/templates/media/index.ts';
import {renderContentStory} from '../../../src/designs/picture-first/templates/content/index.ts';
import {contactAddress,safeAddress} from '../../../src/designs/picture-first/templates/content/text.ts';
import {pagePhotos} from '../../../src/designs/picture-first/page-photos.ts';
const nonblank=v=>typeof v==='string'&&!!v.trim();
const pathOK=p=>typeof p==='string'&&(p==='/'||/^\/(?:[A-Za-z0-9_~.\-]+\/)*[A-Za-z0-9_~.\-]+\/?$/.test(p))&&p.split('/').every(s=>s!=='.'&&s!=='..');
const link=v=>pathOK(v.href)?{label:v.label,path:v.href}:safeAddress(v.href)?{label:v.label,address:v.href}:(()=>{throw Error('Invalid base fixture link');})();
const esc=v=>v.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const heading=p=>nonblank(p.content?.page_header?.heading)?p.content.page_header.heading:p.title;
const order=(a,b)=>(a.nav_order??Infinity)-(b.nav_order??Infinity)||a.id-b.id;
function map(page,library,media){
 const photos=pagePhotos(library,media),story={title:page.title,sections:[],textSections:[]},sequence=[];
 const add=s=>{sequence.push({kind:'text',index:story.textSections.length});story.textSections.push(s);};
 const populated=v=>v!==undefined&&v!==null&&v!=='';
 const allowed={content_hero:['centered','image_right'],rich_text:['default'],image_link_text:['image_left','image_right'],contact_intro:['left','center','right'],contact_details:['left','center','right'],slot_section:['feature_split','text','link_list','contact_visit','picture_scenes','faq','call_to_action']};
 for(const [index,s] of page.content.sections.entries()){
  if(!allowed[s.type]?.some(l=>s.layout===s.type+'.'+l))throw Error('Unsupported base fixture section');
  const context=`${page.path} section ${index+1} (${s.id??s.type})`,v=s.type==='slot_section'?s.content.values:s.content,layout=s.layout.split('.').at(-1);
  if(layout==='picture_scenes'||layout==='faq'){
   if(layout==='faq')add({kind:'questions',questions:v.questions.map(q=>({question:q.question,answer:q.answer}))});
   else for(const [position,part] of v.sections.entries()){
    const number=typeof part.number==='string'&&part.number.trim()!==''&&Number.isFinite(Number(part.number))?Number(part.number):position+1;
    sequence.push({kind:'picture',index:story.sections.length});story.sections.push({number,...(nonblank(part.heading)?{heading:part.heading}:{}),body:part.body,image:photos.add(part.image,context),...(part.link!=null&&part.link!==''?{link:link(part.link)}:{})});
   }
   continue;
  }
  if(layout==='call_to_action'){add({kind:'links',title:v.title,...(nonblank(v.text)?{intro:v.text}:{}),links:[v.action,v.second_action].filter(x=>x!=null&&x!=='').map(link)});continue;}
  if(layout==='contact_visit'){
   const contact={kind:'contact'};
   for(const key of ['title','name','intro','address','hours','reach_label','address_label','hours_label'])if(nonblank(v[key]))contact[key]=v[key];
   for(const key of ['email','phone','action'])if(populated(v[key]))contact[key]=link(v[key]);
   if(populated(v.photo))contact.image=photos.add(v.photo,context,true);
   if(populated(v.socials))contact.socials=v.socials.flatMap(item=>populated(item.link)?[link(item.link)]:[]);
   add(contact);continue;
  }
  if(s.type==='contact_details'){
   const contact={kind:'contact'};
   for(const key of ['email','phone'])if(nonblank(v[key])){const prefix=key==='email'?'mailto:':'tel:',href=v[key].toLowerCase().startsWith(prefix)?v[key]:prefix+(key==='phone'?v[key].replace(/[\s().-]/g,''):v[key]);if(!contactAddress(key,href))throw Error('Invalid fixture contact');contact[key]=link({label:v[key],href});}
   if(nonblank(v.location))contact.address=v.location;add(contact);continue;
  }
  if(layout==='link_list'){add({kind:'links',title:v.title,...(nonblank(v.intro)?{intro:v.intro}:{}),links:v.links.map(e=>link(e.link??e))});continue;}
  const title=v.title??v.heading??v.headline,body=v.story??v.body,photo=v.photo??v.image;
  if(photo){sequence.push({kind:'picture',index:story.sections.length});story.sections.push({heading:title,body,image:photos.add(photo,context),...(nonblank(v.eyebrow)?{eyebrow:v.eyebrow}:{number:index+1}),...(v.action||v.primary_action?{link:link(v.action??v.primary_action)}:{})});}
  else add({kind:'text',...(nonblank(title)?{heading:title}:{}),body});
 }
 if(sequence.some((e,i)=>e.kind==='picture'&&sequence.slice(0,i).some(p=>p.kind==='text')))story.order=sequence;
 return{library:photos.library,story};
}
export async function renderBase(input){
 const translated=fromCms(input.site,input.pages,input.media),library=translated.library;
 const site=translated.site.logo!==undefined&&input.imageUrl?{...translated.site,logo:{...translated.site.logo,src:input.imageUrl(translated.site.logo.src)}}:translated.site;
 if(input.footer?.show_site_name===false)site.footerName=false;
 const pages=input.pages.filter(p=>p.published),page=pages.find(p=>p.path===input.path),options={head:input.page,href:input.href};
 const imageUrl=i=>input.imageUrl?input.imageUrl(i.original):i.original,itemFor=i=>input.media.find(m=>String(m.id)===i.id),mediaPath=m=>`/${m.collection}/${m.category}/${m.slug}`;
 const collection=(name,category)=>({...library,images:library.images.filter(i=>{const item=itemFor(i);return item.collection===name&&(category===undefined||item.category===category);})});
 const ask=pages.find(p=>p.template==='contact')?.path??'/';
 const result=(html,p)=>{if(p){const title=[p.seo_title,input.site.seo_defaults?.title,p.title,site.name].find(nonblank);html=html.replace(/<title>[^<]*<\/title>/,()=>`<title>${esc(title)}</title>`);}return{kind:'page',status:200,html};};
 if(!page){
  if(input.pages.some(p=>p.path===input.path))return{kind:'not_found'};
  const image=library.images.find(i=>mediaPath(itemFor(i))===input.path);if(!image)return{kind:'not_found'};
  const item=itemFor(image),back=pages.find(p=>p.template==='media'&&p.path===`/${item.collection}/${item.category}`)??pages.find(p=>p.template==='media'&&p.path===`/${item.collection}`);
  return result(await renderMediaPiece(site,collection(item.collection,item.category),{image:image.id,backLabel:back?heading(back):site.name,backPath:back?.path??'/'},imageUrl,i=>mediaPath(itemFor(i)),()=>ask,input.path,options));
 }
 const show=Array.isArray(page.content)||page.content?.show_page_header!==false;
 if(page.template==='home'&&input.path==='/'){
  let own,chosen;
  for(const [index,s] of page.content.sections.entries()){
   if(s.type!=='slot_section'||!['slot_section.scroll_collection','slot_section.feature_split','slot_section.call_to_action','slot_section.gallery_strip'].includes(s.layout))throw Error('Unsupported base Home fixture');
   const values=s.content.values;
   if(!own&&s.layout==='slot_section.gallery_strip'&&Array.isArray(values.photos)&&values.photos.length)own=homePhotos(values.photos,input.media,`Home section ${index+1} (${s.id??s.layout})`,input.imageUrl??(p=>p));
   if(!chosen)chosen=Object.values(values).find(v=>v&&nonblank(v.label)&&pathOK(v.href));
  }
  const fallback=[...pages].sort(order).find(p=>p.template==='media'&&p.nav_parent_id==null),homeLink={homeLinkLabel:chosen?.label??'See the work',homeLinkPath:chosen?.href??fallback.path};
  return result(await renderHome(site,library,own?{ownPictures:own,...homeLink}:{featuredPieces:featuredPieces(input.media,library),...homeLink},imageUrl,options),page);
 }
 if(page.template==='media'){
  const children=pages.filter(p=>p.template==='media'&&p.nav_parent_id===page.id).sort(order);
  if(children.length){const categories=children.map(child=>{const parts=child.path.slice(1).split('/'),image=collection(parts[0],parts.at(-1)).images[0];return{name:nonblank(child.nav_label)?child.nav_label:child.title,path:child.path,...(image?{image:image.id}:{})};});return result(await renderMediaIndex(site,library,{title:heading(page),categories,show_page_header:show},imageUrl,input.path,options),page);}
  const parts=page.path.slice(1).split('/'),intro=page.content?.page_header?.intro;
  return result(await renderMediaCategory(site,collection(parts[0],parts[1]),{title:heading(page),show_page_header:show,category:parts[1],...(nonblank(intro)?{intro}:{})},imageUrl,()=>ask,input.path,options),page);
 }
 if(page.template==='content'||page.template==='contact'){
  const mapped=map(page,library,input.media),parent=pages.find(p=>p.id===page.nav_parent_id)??page,children=pages.filter(p=>p.nav_parent_id===parent.id&&p.show_in_nav).sort(order);
  const navigation=children.length?{navigation:[parent,...children].map(p=>({label:nonblank(p.nav_label)?p.nav_label:p.title,path:p.path,current:p.id===page.id}))}:{};
  return result(await renderContentStory(site,mapped.library,{...mapped.story,...navigation,show_page_header:show},imageUrl,d=>d.original,input.path,options),page);
 }
 throw Error('Unsupported base fixture template');
}
