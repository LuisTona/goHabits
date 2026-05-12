import { Component, Output, EventEmitter } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../services/auth.service";
import { Router } from "@angular/router";
@Component({
    selector: 'app-buscar-usuario',
    imports: [],
    templateUrl: './buscar-usuario.html',
    styleUrls: ['./buscar-usuario.css']
})
export class BuscarUsuario {

    constructor(private http: HttpClient, private authService: AuthService, private router: Router) {}
    private readonly apiUrl = "http://localhost:8000";

    @Output() cerrar = new EventEmitter<void>();
    searchUserTimeout: any;
    usuariosEncontrados: any[] = [];
    cerrarModal() {
        this.cerrar.emit();
    }

    searchUser() {
        const token = this.authService.getToken();
        if(!token) return;

        const inputElement = document.querySelector('input') as HTMLInputElement;
        const value = inputElement.value;
        if(value.trim() === '' || value.trim() === null || !value){ return this.usuariosEncontrados = [];}
        
        if(this.searchUserTimeout) {
            clearTimeout(this.searchUserTimeout);
        }
        

        this.searchUserTimeout = setTimeout(() => {
            const query = encodeURIComponent(value.trim());

            this.http.get<any[]>(`${this.apiUrl}/usuarios/search?query=${query}`,
                { headers: { Authorization: `Bearer ${token}` } }).subscribe({
                    next: (res) => {
                        this.usuariosEncontrados = res;
                    },
                    error: (err) => {
                        console.error(err);
                    }
                }
            );
            
        }, 1000);
        return;
    }
    
    getImagenUsuario(usuario:any){
        return usuario.imagenUrl
        ? `${this.apiUrl}${usuario.imagenUrl}`
        : './defaultImage.jpg';
    }

    seleccionarUsuario(usuario: any) {
        this.usuariosEncontrados = [];
        this.cerrar.emit();
        setTimeout(() => {
            this.router.navigate(['/usuario', usuario.id]);
        }, 200);
    }

    
}