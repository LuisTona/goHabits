import { Component } from '@angular/core';
import { RouterLink, Router } from '@angular/router';
import { AddHabit } from '../../features/add-habit/add-habit';
import {AuthService} from '../../services/auth.service'

@Component({
  selector: 'app-menu-lateral',
  imports: [ RouterLink, AddHabit ],
  templateUrl: './menu-lateral.html',
  styleUrl: './menu-lateral.css',
})
export class MenuLateral {
  constructor(private router: Router, private auth: AuthService) {}
  
  mostrarModal: boolean = false;
  
  abrirModal(){
    this.mostrarModal = true;
  }

  cerrarModal(){
    this.mostrarModal = false;
  }
  
  cerrarSesion(){
    this.auth.logout()
    this.router.navigate(['/auth']);
  }
}
