import { Component, Input, Output, EventEmitter } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { AuthService } from "../../services/auth.service";
import { FormsModule } from '@angular/forms';
@Component({
  selector: 'app-modal-editar-habito',
  imports: [FormsModule],
  templateUrl: './modal-editar-habito.html',
  styleUrls: ['./modal-editar-habito.css'],
})

export class ModalEditarHabito{
    @Output() cerrar = new EventEmitter<void>()
    @Output() actualizado = new EventEmitter<any>() 
    @Input() habito:any
    constructor(private http: HttpClient, private auth: AuthService) {}
    private readonly apiUrl = 'http://localhost:8000';
    formData = {
        frecuencia: 'diario',
        objetivo: 1,
        tiempo: 10,
        notificaciones: false
    };
    errores = {
        objetivo: '',
        tiempo: ''
    };
    guardando: boolean = false;

    ngOnInit() {
        this.habito.duracionHabito = Number(this.habito.duracionHabito) / 60
        if(!this.guardando){
            this.formData = {
                frecuencia: this.habito.frecuencia ?? 'diario',
                objetivo: this.habito.objetivo ?? 1,
                tiempo: this.habito.duracionHabito ?? 10,
                notificaciones: this.habito.notificaciones ?? false
            };
        }
    }
    
    cerrarModal(){
        if(this.guardando) return
        this.cerrar.emit()
    }

    guardarCambios(){
        if (!this.validarFormulario()) return;
        this.formData.tiempo = this.formData.tiempo * 60
        const token = this.auth.getToken()
        if(!token)return

        this.guardando = true;

        this.http.put<any>(`${this.apiUrl}/usuarios/editarHabito/${this.habito.id}`, this.formData,{ headers: { Authorization: `Bearer ${token}` } }).subscribe({
            next: () => {
                this.actualizado.emit({
                    ...this.habito,
                    frecuencia: this.formData.frecuencia,
                    objetivo: this.formData.objetivo,
                    duracionHabito: this.formData.tiempo,
                    notificaciones: this.formData.notificaciones
                });
                
                this.guardando = false;
            },
            error: (err) => {
                console.error(err);
                this.guardando = false;
            }
        });
    }


    getMaxObjetivo(): number {
        if (this.formData.frecuencia === 'diario') return 1;
        if (this.formData.frecuencia === 'semanal') return 7;
        if (this.formData.frecuencia === 'mensual') return 30;

        return 1;
    }

    validarFormulario(): boolean {
        this.errores = {
            objetivo: '',
            tiempo: ''
        };

        const maxObjetivo = this.getMaxObjetivo();

        if (!this.formData.objetivo || this.formData.objetivo < 1) {
            this.errores.objetivo = 'El objetivo mínimo es 1.';
        }

        if (this.formData.objetivo > maxObjetivo) {
            this.errores.objetivo =
            `Para frecuencia ${this.formData.frecuencia}, el objetivo máximo es ${maxObjetivo}.`;
        }

        if (!this.formData.tiempo || this.formData.tiempo < 10) {
            this.errores.tiempo = 'El tiempo mínimo debe ser de 10 minutos.';
        }

        return !this.errores.objetivo && !this.errores.tiempo;
    }
}