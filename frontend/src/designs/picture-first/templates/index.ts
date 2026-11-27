import { homeTemplate } from './home/index.ts';
import { mediaIndexTemplate, mediaCategoryTemplate, mediaPieceTemplate } from './media/index.ts';
import { contentStoryTemplate, contentContactTemplate } from './content/index.ts';

export { homeTemplate, mediaIndexTemplate, mediaCategoryTemplate, mediaPieceTemplate, contentStoryTemplate, contentContactTemplate };
/** Pass explicitly to the content reader/checker; no generator integration. */
export const allTemplates = [homeTemplate, mediaIndexTemplate, mediaCategoryTemplate, mediaPieceTemplate, contentStoryTemplate, contentContactTemplate];
