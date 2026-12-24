import { lookFixture } from './look-fixture.mjs';

export function footerFixture() {
  const d = lookFixture('picture-first');
  Object.assign(d.site.identity,{logo_path:'/media/logo.svg',logo_alt_text:'Studio logo',look:'picture_first'});
  d.footer = {enabled:true,layout_preset:'compact',content_width:'site',text_direction:'ltr',show_site_name:true,show_logo:true,
    brand_layout:'inline',logo_max_height:'sm',show_page_links:true,show_custom_links:true,link_layout:'inline',
    show_top_border:true,border_thickness:'medium',show_copyright:true,show_tagline:true,show_social_links:true,
    content:{tagline:'Footer only',copyright:{mode:'custom',text:'Made by {site_name}'},
      custom_links:[{id:'a',label:'Notes <1>',href:'/about?q=1#notes',target:'self'},{id:'z',label:'Outside',href:'https://outside.test',target:'blank'}],
      social_links:[{id:'s',platform:'social',label:'Studio online',href:'/contact'}]}};
  return d;
}
