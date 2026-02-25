import { Component, Output, EventEmitter } from "@angular/core";
import { HttpClient } from "@angular/common/http";

@Component({
    selector: 'app-buscar-usuario',
    imports: [],
    templateUrl: './buscar-usuario.html',
    styleUrls: ['./buscar-usuario.css']
})
export class BuscarUsuario {

    constructor(private http: HttpClient) {}
    private readonly apiUrl = "http://localhost:8000";

    @Output() cerrar = new EventEmitter<void>();
    searchUserTimeout: any;

    cerrarModal() {
        this.cerrar.emit();
    }

    searchUser($event: any) {
        clearTimeout(this.searchUserTimeout);
        this.searchUserTimeout = setTimeout(() => {
            // this.http.get(`${this.apiUrl}/api/users/search?query=${$event.target.value}`).subscribe((response) => {
            //     console.log("Usuarios encontrados: ", response);
            // });
            
        }, 500);
    }
}