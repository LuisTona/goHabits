import { Component, Input } from "@angular/core";
import { RouterLink, RouterOutlet } from "@angular/router";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../services/auth.service";
import { ModalImagen } from "../modal-imagen/modal-imagen";

@Component({
    selector: 'perfil-layout',
    templateUrl: './perfilLayout.html',
    styleUrls: ['./perfilLayout.css'],
    imports: [RouterLink, ModalImagen, RouterOutlet]
})
export class PerfilLayout {
    constructor(private http: HttpClient, private authService: AuthService){}
    private readonly apiUrl = "http://localhost:8000";
    userData: any = {};
    modalImagenVisible: boolean = false;
    imagenUrl: string = '';
    usuariosSeguidosSeguidores!:{
      seguidores:number,
      seguidos:number
    }
    ngOnInit() {
    const token = this.authService.getToken();
    this.http.get<any>(`${this.apiUrl}/usuarios/perfil/me`, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
      next: (res) => {
        this.userData = res;
        if(this.userData.imagenUrl) this.imagenUrl = this.apiUrl + this.userData.imagenUrl;
        this.getSeguidoresSeguidos()
      },
      error: (err) => {
        console.error(err);
      }
    });
  }
  mostrarModalImagen() {
    this.modalImagenVisible = true;
  }
  cerrarModalImagen() {
    this.modalImagenVisible = false;
  }
  getSeguidoresSeguidos(){
    const token = this.authService.getToken()
    this.http.get<any>(`${this.apiUrl}/usuarios/getSeguidoresSeguidos`, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
      next: (res)=>{
        this.usuariosSeguidosSeguidores = res
      },
      error:(err)=>{
        console.error(err);
      }
    })
  }
 }