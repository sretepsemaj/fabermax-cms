import AboutTemplate from './templates/about/AboutTemplate.astro';
import ContactTemplate from './templates/contact/ContactTemplate.astro';
import StoryTemplate from './templates/story/StoryTemplate.astro';
import ContentTemplate from '../templates/content/public/template.astro';
import ImageTemplate from '../templates/images/public/template.astro';

export const cmsTemplateRegistry = {
	about: AboutTemplate,
	contact: ContactTemplate,
	story: StoryTemplate,
	content: ContentTemplate,
	images: ImageTemplate,
};