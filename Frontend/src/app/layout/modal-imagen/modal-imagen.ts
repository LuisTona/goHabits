import { Component, ElementRef, EventEmitter, Output, ViewChild } from '@angular/core';
import { CdkDrag } from '@angular/cdk/drag-drop';
import { FormsModule } from "@angular/forms";
import { HttpClient } from "@angular/common/http";

@Component({
    selector: "app-modal-imagen",
    imports: [CdkDrag, FormsModule],
    templateUrl:"./modal-imagen.html",
    styleUrls: ["./modal-imagen.css"]
})
export class ModalImagen {
    constructor(private http: HttpClient, ){}

    @Output() cerrar = new EventEmitter<void>();
    @ViewChild('previewImagen') previewImagen?: ElementRef;
    previewUrl: string = '';
    steps: number = 1;
    imagenSeleccionada: File | null = null;
    buttonDisabled: boolean = false;

    cerrarModal() {
        this.cerrar.emit();
    }
    
    crearImagen(){
        let input = document.createElement("input");
        input.type = "file";
        input.accept = "image/*";
        input.click();
        input.onchange = () => {
            const file = input.files?.[0];
            this.imagenSeleccionada = file || null
            ;
            if (file) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    const imageDataUrl = document.getElementById("imagenPreview") as HTMLImageElement;
                    this.previewUrl = e.target?.result as string;
                    imageDataUrl.src = e.target?.result as string;
                };
                reader.readAsDataURL(file);
                this.steps = this.steps + 1;
            }
        };
    }
    volver(){
        this.steps = this.steps - 1;
        if(this.steps === 1) {
            this.previewUrl = '';
            this.imagenSeleccionada = null;
        }
    }
    
    guardarImagen() {
        const formData = new FormData();

        if(this.imagenSeleccionada) {
            formData.append('imagen', this.imagenSeleccionada);
        }
        
        this.buttonDisabled = true

        const intervalo = setTimeout(() => {
            this.http.put('http://localhost:8000/usuarios/editarImagenUsuario', formData).subscribe({
                next: (response) => {
                    console.log('Imagen de perfil actualizada con éxito:', response);
                    
                    this.cerrarModal();
                    
                    clearInterval(intervalo)
                    
                    window.location.reload();
                },
                error: (err) => {
                    this.buttonDisabled = false;
                    console.error('Error al actualizar la imagen de perfil:', err);
                }
            });
        },2000)
    }

}