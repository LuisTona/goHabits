import { Component } from '@angular/core';
import { RouterLink, Router, } from '@angular/router';
import { AddHabit } from '../../features/add-habit/add-habit';
import { BuscarUsuario } from '../../features/buscarUsuario/buscar-usuario';
import { Notificaciones } from '../../features/notificaciones/notificaciones';
import {AuthService} from '../../services/auth.service'
import{ HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-menu-lateral',
  imports: [RouterLink, AddHabit, BuscarUsuario, Notificaciones],
  templateUrl: './menu-lateral.html',
  styleUrl: './menu-lateral.css',
})
export class MenuLateral {
  constructor(private router: Router, private auth: AuthService, private http: HttpClient) {}
  private apiUrl = 'http://localhost:8000';
  mostrarModal: boolean = false;
  mostrarModalBuscar: boolean = false;
  mostrarModalNotificaciones: boolean = false;

  imagenUrl: string = '';
  
  ngOnInit() {
    const token = this.auth.getToken();
    this.http.get(`${this.apiUrl}/usuarios/getImagenUsuario`, { headers: { 'Authorization': `Bearer ${token}` } }).subscribe({
      next: (response: any) => {
        this.imagenUrl = this.apiUrl + response.imagenUrl;
      },
      error: (err) => {
        console.error('Error al cargar la imagen de perfil:', err);
      }
    });
  }
  isRouteActivate(route: string): Boolean{
    return this.router.url === route;
  }
  isRouteActivateStart(route: string): Boolean{
    return this.router.url.startsWith(route);
  }

  abrirModal(target: string) {
    if(target === "crear") {
      this.mostrarModal = true;
    } else if(target === "buscar") {
      this.mostrarModalBuscar = true;
    }else if(target ==="notificaciones"){
      this.mostrarModalNotificaciones = true;
    }
  }
  
  cerrarModal(target: string) {
    if(target === "crear") {
      this.mostrarModal = false;
    } else if(target === "buscar") {
      this.mostrarModalBuscar = false;
    }else if(target ==="notificaciones"){
      this.mostrarModalNotificaciones = false;
    }
  }
  
  cerrarSesion(){
    this.auth.logout().subscribe({
      next: () => {
        this.auth.setToken(null);
        this.router.navigate(['/auth']);
      },
      error: (err) => {
        console.error('Error al cerrar sesión:', err);
      }
    });
  }
}
