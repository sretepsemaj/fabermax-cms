export const site = Object.freeze({ name: 'Invented Studio', tagline: 'Small painted studies', nav: [{ label: 'Work', path: '/work/' }] });
export const library = { site: 'invented', images: Array.from({ length: 6 }, (_, i) => ({ id: `study-${i}`, original: `${String(i).repeat(64)}.png`, width: [120,80,90][i%3], height: [80,120,90][i%3], title: `Study ${i}`, category: 'studies', alt: `Fabricated study ${i}`, piece: { medium: 'Ink', size: 'Small' } })) };
export const content = (count = 3) => ({ featuredPieces: library.images.slice(0,count).map(i => i.id).reverse(), homeLinkLabel: 'See work', homeLinkPath: '/work/' });
export const imageUrl = (image: {width:number; height:number}) => `/fixtures/${image.width}-${image.height}.svg`;
