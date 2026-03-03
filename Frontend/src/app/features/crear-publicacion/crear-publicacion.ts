import { Component, ElementRef, ViewChild } from "@angular/core";
import { EventEmitter, Output } from "@angular/core";
import { AfterViewChecked } from "@angular/core";
// Futuro: implementar drag and drop para mover la imagen dentro del recuadro de previsualización
// para elegir la parte de la imagen que se mostrará en la previsualización, 
// ya que ahora mismo se muestra el centro de la imagen y no se puede cambiar eso
// así que si el usuario sube una imagen que no es cuadrada, puede que la parte más importante de la imagen no se muestre en la previsualización, 
// eso puede hacer que sea un problema para el usuario -->
import {CdkDrag} from "@angular/cdk/drag-drop";
import { FormsModule } from "@angular/forms";
@Component({
    selector: "app-crear-publicacion",
    imports: [CdkDrag, FormsModule],
    templateUrl:"./crear-publicacion.html",
    styleUrls: ["./crear-publicacion.css"]
})

export class CrearPublicacion {

    @Output() cerrar = new EventEmitter<void>();
    @ViewChild('previewImagen') previewImagen?: ElementRef;

    previewUrl: string = '';
    steps: number = 1;
    nextStep: boolean = true;
    imegenSeleccionada: File | null = null;
    descripcion: string = '';

    pos = {x: 0, y: 0};
    ox: number = 50;
    oy: number = 50;

    private lastPostion = {x: 0, y: 0};
    private extraW: number = 0;
    private extraH: number = 0;

    cerrarModal() {
        this.cerrar.emit();
    }

    crearPublicacion(){
        let input = document.createElement("input");
        input.type = "file";
        input.accept = "image/*";
        input.click();
        input.onchange = () => {
            const file = input.files?.[0];
            this.imegenSeleccionada = file || null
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
                this.nextStep = false;
            }
        };
        
    }

    volver(){
        this.previewUrl = '';
        this.steps === 3 || this.steps <= 1 ? this.steps = 1 : this.steps = this.steps - 1;
        this.nextStep = true
    }

    siguiente(){
        this.steps = this.steps + 1;
        this.nextStep = true;
    }

    iniciarMover(event: any) {
        event.source.reset();
        this.lastPostion = {x: 0, y: 0};
        
        const frame = document.querySelector(".imagenPublicacion") as HTMLImageElement;
        const imagen = document.querySelector("#imagenPreview") as HTMLImageElement;
    
        const fw = frame.clientWidth;
        const fh = frame.clientHeight;
    
        const iw = imagen.naturalWidth;
        const ih = imagen.naturalHeight;
    
        const coverScale = Math.max(fw / iw, fh / ih);
        const renderW = iw * coverScale;
        const renderH = ih * coverScale;
    
        this.extraW = Math.max(0, renderW - fw);
        this.extraH = Math.max(0, renderH - fh);

        
    }
    
    moverImagen(event: any) {
        const p = event.source.getFreeDragPosition();

        const deltaX = p.x - this.lastPostion.x;
        const deltaY = p.y - this.lastPostion.y;
        this.lastPostion = p;

        if(this.extraW > 0) {this.ox = this.clamp(this.ox - (deltaX / this.extraW) * 100, 0, 100);}
        if(this.extraH > 0) {this.oy = this.clamp(this.oy - (deltaY / this.extraH) * 100, 0, 100);}

        this.actualizarEncuadre();
    }
    
    finMover(event: any) {
        event.source.reset();
        this.lastPostion = {x: 0, y: 0};
    }

    actualizarEncuadre() {
        const frame = document.querySelector(".imagenPublicacion") as HTMLElement | null;
        if(!frame) return;
        frame.style.setProperty('--ox', `${this.ox}%`);
        frame.style.setProperty('--oy', `${this.oy}%`);
    }

    clamp(value: number, min: number, max: number): number {
        return Math.max(min, Math.min(value, max));
    }

    ngAfterViewChecked() {
        this.actualizarEncuadre();
    }

    publicar(){
        const informacionPublicacion = {
            imagen: this.imegenSeleccionada,
            descripcion: this.descripcion,
            ox: this.ox,
            oy: this.oy
        };
        console.log(informacionPublicacion);
        // Aquí se implementará la lógica para publicar la imagen con su descripción, 
        // se enviará una petición al backend con la imagen y la descripción para que se guarde en la base de datos y se muestre en el feed de publicaciones
    }
}