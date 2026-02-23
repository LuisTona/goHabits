import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../services/auth.service';
@Component({
  selector: 'app-auth',
  imports: [FormsModule],
  templateUrl: './auth.html',
  styleUrls: ['./auth.css'],
})

export class Auth {

  constructor(private http: HttpClient, private router: Router, private auth: AuthService) {}
  private readonly apiUrl = "http://localhost:8000";
  location: string = 'login';
  
  logUser = {
    username: '',
    password: ''
  }
  errorLogin: string = '';

  registerUser = {
    username: '',
    password: '',
    email: '',
  }
  confirmPassword: string = '';
  errorMessage: string = '';
  okMessage: string = '';
  
  // Funcion para saber que mostrar el login o el registro
  setLocation(event: Event) {
    event.preventDefault();
    const target = event.target as HTMLElement;
    this.location = target.getAttribute('data-location') || '';
    this.resetMessages();
  }
  // funcion de loggeo
  login(){
    this.auth.login(this.logUser.username, this.logUser.password).subscribe({
        next: (res) => {
          this.logUser = { username: '', password: '' }; 
          this.router.navigate(['/home']);
          
        },
        error: (err) => {
          this.errorLogin = 'Credenciales incorrectas. Inténtalo de nuevo.';
        }
        
      })
    }
    
  // funcion de registro
  register() {
    if (this.registerUser.password !== this.confirmPassword) {
      this.errorMessage = 'Las contraseñas no coinciden';
      return;
    }
    this.http.post<any>(`${this.apiUrl}/registro`, this.registerUser).subscribe({
      next: (res) => {
        
        this.registerUser = { username: '', password: '', email: '' };
        this.confirmPassword = '';

        this.okMessage = 'Registro exitoso. Redirigiendo al login...';
        setTimeout(() => {
          this.location = 'login';
        }, 1000);
      },
      error: (err) => {
        this.errorMessage = 'Ha ocurrido un error durante el registro';
        console.error('Error during registration:', err);
      }
      
    })
  }
  
  resetMessages() {
    this.errorMessage = '';
    this.okMessage = '';
    this.errorLogin = '';
    this.confirmPassword = '';
    this.registerUser = { username: '', password: '', email: ''};
    this.logUser = { username: '', password: '' }; 
  }
}
