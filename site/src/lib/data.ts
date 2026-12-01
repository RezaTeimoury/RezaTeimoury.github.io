// Shared site data + helpers
import siteData from '../data/site-data.json';

export const site = {
  name: 'گالنی',
  tagline: 'مرجع تخصصی علوم پزشکی',
  description: 'گالنی — مرجع تخصصی علوم پزشکی: دوره‌های آموزشی رایگان تصویربرداری پزشکی، فیزیک پزشکی و رادیوبیولوژی، مقالات و منابع آموزشی.',
  url: 'https://galleny.com',
};

export const categories = siteData.categories as Category[];
export const courses = siteData.courses as Course[];
export const posts = siteData.posts as Post[];

export interface Category { id: number; name: string; slug: string; url: string; count: number; description: string; }
export interface Lesson { title: string; duration: string; preview: boolean; }
export interface Section { title: string; lessons: Lesson[]; }
export interface Course {
  id: number; slug: string; url: string; title: string; excerpt: string; content: string;
  categories: { id: number; name: string; slug: string; url: string }[];
  tags: string[]; author: string; instructors: string[];
  sections: Section[]; totals: { lessons: string; duration: string };
  nLessons: number; thumb: string; date: string; videoUrl: string; videoEmbed: string;
}
export interface Post {
  id: number; slug: string; url: string; title: string; excerpt: string; content: string;
  author: string; date: string; categories: string[]; thumb: string; featuredMedia: number;
}

export const navCategories = categories.slice(0, 8);

export function courseThumb(course: Course): string {
  return course.thumb;
}
