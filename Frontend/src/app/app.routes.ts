import { Routes } from '@angular/router';
import { Home } from './home/home';
import { Habitos } from './features/habitos/habitos';
import { Auth } from './layout/auth/auth';
import { AppShell } from './layout/app-shell/app-shell';
import { Perfil } from './features/usuario/perfil/perfil';
import { Progreso } from './features/usuario/progreso/progreso';
import { Configuracion } from './features/usuario/configuracion/configuracion';
import { authGuard } from './services/auth.guard';
import { guestGuard } from './services/auth.guest.guard';
import { PerfilUsuario } from './features/perfil-usuario/perfil-usuario';
import { PerfilLayout } from './layout/perfilLayout/perfilLayout';

// Rutas de la aplicacion
export const routes: Routes = [
  {path: '', redirectTo: 'auth', pathMatch: 'full'}, 

  {path: 'auth', component: Auth, canActivate: [guestGuard]},
  
  {
    path: '',
    component: AppShell,
    canActivate: [authGuard],
    children: [
      {path: 'home', component: Home},
      {path: 'habitos', component: Habitos},
      {
        path: 'perfil',
         component: PerfilLayout,
        children:[
          {
            path:'',
            component:Perfil
          },
          {
            path: 'progreso',
            component: Progreso
          },
          {
            path: 'configuracion',
            component: Configuracion
          },
        ]  
      },
      {path: 'usuario/:id', component: PerfilUsuario}
    ]
  },
];
