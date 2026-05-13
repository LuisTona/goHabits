import { Component, ElementRef, ViewChild } from "@angular/core";
import { EventEmitter, Output, Input } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { ModalMensaje } from "../../layout/modal-mensaje/modal-mensaje";
// Futuro: implementar un zoom en la imagen para que el usuario pueda ajustar mejor el encuadre, 
// se puede hacer con un slider que ajuste el tamaño de la imagen dentro del marco de publicación, 
// y se puede implementar con CSS utilizando transform: scale() para hacer zoom in y zoom out en la imagen, 
// y ajustando el valor de scale según el valor del slider.
import {CdkDrag} from "@angular/cdk/drag-drop";
import { FormsModule } from "@angular/forms";
@Component({
    selector: "app-crear-publicacion",
    imports: [CdkDrag, FormsModule, ModalMensaje],
    templateUrl:"./crear-publicacion.html",
    styleUrls: ["./crear-publicacion.css"]
})

export class CrearPublicacion {

    constructor(private http: HttpClient) {}
    @Output() cerrar = new EventEmitter<void>();
    @Input() idHabito: number | null = null;
    @Input() tipo: string | null = null;

    @ViewChild('previewImagen') previewImagen?: ElementRef;
    mostrarModal: boolean = false;
    mensajeModal: string = '';
    accionModal: string = '';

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
        console.log(this.idHabito, this.tipo);
        if(!this.idHabito || !this.tipo) {
            console.error('No se puede crear publicación sin hábito asociado');
            return;
        };
        if(!this.imegenSeleccionada ) return;

        const formData = new FormData();

        if(this.imegenSeleccionada) {
            formData.append('imagen', this.imegenSeleccionada);
        }
        formData.append('descripcion', this.descripcion);
        formData.append('ox', this.ox.toString());
        formData.append('oy', this.oy.toString());
        formData.append('idHabito', this.idHabito.toString())
        formData.append('tipo', `${this.tipo}`)

        this.http.post("http://localhost:8000/usuarios/crearPublicacion", formData)
        .subscribe({
            next: (response) => {
                this.mensajeModal = "Publicación creada con éxito.";
                this.accionModal = "realizado";
                this.mostrarModal = true;
            },
            error: (error) => {
                console.error(error);
                this.mensajeModal = "Error al crear la publicación. Por favor, inténtalo de nuevo.";
                this.accionModal = "error";
                this.mostrarModal = true;
            }
        });
    }
}