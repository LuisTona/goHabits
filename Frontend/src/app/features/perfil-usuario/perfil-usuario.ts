import { Component, Input } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { ActivatedRoute } from "@angular/router";
import { Publicaciones } from "../publicaciones/publicaciones";
import { AuthService } from "../../services/auth.service";
import { CommonModule } from "@angular/common";
@Component({
    selector: 'app-perfil-usuario',
    templateUrl: './perfil-usuario.html',
    styleUrls: ['./perfil-usuario.css'],
    imports: [Publicaciones, CommonModule]
})
export class PerfilUsuario {
    @Input() usuario: any;
    constructor(private http: HttpClient, private route: ActivatedRoute, private auth:AuthService) {}
    userData!: {
        id: number,
        username: string,
        imagenUrl: string,
        privacy: boolean,
        estadoRelacion: string,
        publicaciones: any[]
    };
    imgUrl: string = '';
    seguidoresSeguidos!:{
        seguidores: number,
        seguidos:number
    }
    private readonly apiUrl= 'http://localhost:8000';
    ngOnInit(){
        this.route.paramMap.subscribe(params =>{
            const id = Number(params.get('id'))

            this.http.get<any>(`${this.apiUrl}/usuarios/perfil/${id}`).subscribe({
                next: (res) => {
                    this.userData = res;
                    if(this.userData.imagenUrl) this.imgUrl = this.apiUrl + res.imagenUrl;
                    this.getSeguidoresSeguidos()
                },
                error: (err) => {
                    console.error(err);
                }
            })
        })
    }
    estadoRelacion(){
        if (this.userData.estadoRelacion === 'siguiendo'){
            return 'Dejar de seguir';
        }else if (this.userData.estadoRelacion === 'pendiente'){
            return 'Solicitado';
        }else if(this.userData.estadoRelacion === 'no_sigue') {
            return this.userData.privacy ? 'Solicitar' : 'Seguir';
        }
        return 'Seguir';
    }
    seguirUsuario(id:number){
        const token = this.auth.getToken()
        if(!token) return
        this.http.post<any>(`${this.apiUrl}/usuarios/toggleSeguir/${id}`, {}, { headers: { Authorization: `Bearer ${token}` } }).subscribe({
            next: (res)=>{
                this.userData.estadoRelacion = res.estadoRelacion;
            }
        })
    }
    getSeguidoresSeguidos(){
        this.http.get<any>(`${this.apiUrl}/usuarios/getSeguidoresSeguidos?id=${this.userData.id}`,).subscribe({
        next: (res)=>{
            this.seguidoresSeguidos = res
        },
        error:(err)=>{
            console.error(err);
        }
        })
    }
    perfilPrivado(user:any){
        if(user.privacy && user.estadoRelacion !== 'siguiendo'){
            return 'privado';
        }
        return '';
    }
}