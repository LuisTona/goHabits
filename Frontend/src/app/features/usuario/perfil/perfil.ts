import { Component } from '@angular/core';
import { Publicaciones } from "../../publicaciones/publicaciones";
import { PerfilLayout } from "../../../layout/perfilLayout/perfilLayout";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../../services/auth.service";

@Component({
  selector: 'app-perfil',
  imports: [Publicaciones, PerfilLayout],
  templateUrl: './perfil.html',
  styleUrls: ['./perfil.css', '../../../styles/userStyles.css'],
})
export class Perfil {
  constructor(private http: HttpClient, private authService: AuthService) {}
  private readonly apiUrl = "http://localhost:8000";
  userData: any = {};
  ngOnInit() {
    const token = this.authService.getToken();
    this.http.get<any>(`${this.apiUrl}/usuarios/perfil/me`, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
      next: (res) => {
        this.userData = res;
      },
      error: (err) => {
        console.error(err);
      }
    });
  }
}
