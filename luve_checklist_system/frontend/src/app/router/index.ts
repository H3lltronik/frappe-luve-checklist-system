import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const MainLayout = () => import('@/app/layouts/MainLayout.vue')
const MainLayoutNoFooter = () => import('@/app/layouts/MainLayoutNoFooter.vue')

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'entry',
    component: () => import('@/app/views/EntryView.vue'),
  },
  {
    path: '/start',
    name: 'start',
    component: () => import('@/features/checklist/views/StartView.vue'),
  },
  {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('@/features/home/views/HomeView.vue'),
      },
    ],
  },
  {
    path: '/upload_zone',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'upload_zone',
        component: () => import('@/features/checklist/views/UploadZoneView.vue'),
      },
    ],
  },
  {
    path: '/partially_finished',
    component: MainLayoutNoFooter,
    children: [
      {
        path: '',
        name: 'partially_finished',
        component: () => import('@/features/checklist/views/PartiallyFinishedView.vue'),
      },
    ],
  },
  {
    path: '/complete',
    component: MainLayoutNoFooter,
    children: [
      {
        path: '',
        name: 'complete',
        component: () => import('@/features/checklist/views/CompleteView.vue'),
      },
    ],
  },
  {
    path: '/invalid-token',
    name: 'invalid_token',
    component: () => import('@/app/views/InvalidTokenView.vue'),
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not_found',
    component: () => import('@/app/views/NotFoundView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
