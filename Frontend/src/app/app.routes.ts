import { Routes } from '@angular/router';
import { Home } from './home/home';
import { Registro } from './registro/registro';
import { Login } from './login/login';

export const routes: Routes = [
  {path: '', redirectTo: 'home', pathMatch: 'full'}, 
  {path: 'home', component: Home},
  {path: 'login', component: Login},
  {path: 'registro', component: Registro}
];
