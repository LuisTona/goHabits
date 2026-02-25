import { Component } from '@angular/core';
import { RouterLink, Router } from '@angular/router';
import { AddHabit } from '../../features/add-habit/add-habit';
import { BuscarUsuario } from '../../features/buscarUsuario/buscar-usuario';
import {AuthService} from '../../services/auth.service'

@Component({
  selector: 'app-menu-lateral',
  imports: [ RouterLink, AddHabit, BuscarUsuario ],
  templateUrl: './menu-lateral.html',
  styleUrl: './menu-lateral.css',
})
export class MenuLateral {
  constructor(private router: Router, private auth: AuthService) {}
  
  mostrarModal: boolean = false;
  mostrarModalBuscar: boolean = false;

  abrirModal(target: string) {
    if(target === "crear") {
      this.mostrarModal = true;
    } else if(target === "buscar") {
      this.mostrarModalBuscar = true;
    }
  }

  cerrarModal(target: string) {
    if(target === "crear") {
      this.mostrarModal = false;
    } else if(target === "buscar") {
      this.mostrarModalBuscar = false;
    }
  }
  
  cerrarSesion(){
    this.auth.logout()
    this.router.navigate(['/auth']);
  }
}
