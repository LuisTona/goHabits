import { Injectable } from "@angular/core";
import { HttpClient } from "@angular/common/http";
import { catchError, Observable, tap, of, map } from "rxjs";

@Injectable({providedIn: "root"})
export class AuthService {
    private access_token: string | null = null;
    private initialized = false;
    private readonly apiUrl = "http://localhost:8000/auth";

    constructor(private http: HttpClient) {}
    
    setToken(token: string | null): void {
        this.access_token = token;
    }

    getToken(): string | null {
        return this.access_token;
    }

    // Funcion que loggea al usuario settea el token y marca que estta inicializado
    login(username: string, password: string): Observable<any> {
        return this.http.post<any>(`${this.apiUrl}/login`, { 'username':username, 'password': password }, {withCredentials: true})
            .pipe(tap(response => {
                this.setToken(response.access_token)
                this.initialized = true;
            }));
    }
    
    // Funcion para refrescar el access_token y comprobar que el usuario esta loggeado o no lo esta
    refreshToken(): Observable<any> {
        return this.http.post<any>(`${this.apiUrl}/refresh`, {}, {withCredentials: true})
            .pipe(
                tap(response => {
                this.setToken(response.access_token)
                this.initialized = true;
                })
            );
    }
    // Funcion para cerrar sesion y eliminar el access token
    logout(): Observable<any> {
        const token = this.getToken();
        return this.http.post(`${this.apiUrl}/logout`, { headers: { Authorization: `Bearer ${token}` } }, {withCredentials: true})
        .pipe(tap(() => {
            this.access_token = null;
            this.initialized = false;
        }));
    }

    isLoggedIn(): boolean {
        return !!this.access_token;
    }
    // Funcion que se ejecuta al iniciar/intentar acceder a cualquier ruta de la aplicacion
    // sincronizando el flujo de la aplicacion
    initSession(): Observable<void> {
        
        if(this.initialized) return of(void 0);
        
        return this.refreshToken().pipe(
            
            catchError(() => {
                this.initialized = true;
                this.access_token = null;
                return of(void 0);
            }),
            tap(() => this.initialized = true),
            map(() => void 0)
        );
    }
    // funcion que comprueba si se ha iniciado (para cancelar comprobaciones innecesarias)
    isInitialized(): boolean {
        return this.initialized;
    }
    getUserId(): number | null {
        const token = this.getToken();
        if (!token) return null;
        this.http.get<any>(`http://localhost:8000/usuarios/getId`, {withCredentials: true}).subscribe({
            next: (response) => {
                return response.id;
            },
            error: (err) => {
                console.error(err);
                return null;
            }
        });
        return null;
    }
}