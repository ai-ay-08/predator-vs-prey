import { 
    Component,
    signal,
    AfterViewInit,
    OnDestroy,
    ViewChild,
    ElementRef,
    inject
} from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { Subscription, timer, concatMap } from 'rxjs';


/** DATA STRUCTURES */

interface Point {
    x: number;
    y: number;
}

// WorldState matches the structure of get_state() in backend/simulation.py. 
// It represents the current state of the simulation, including the dimensions of the world, 
// elapsed time, generation number, and the positions of prey and food.
interface WorldState {
    width: number;
    height: number;
    elapsed_simulation_seconds: number;
    generation_number: number;
    prey: Point[];
    food: Point[];
}


/** COMPONENT SETUP */

@Component({
    imports: [RouterOutlet],
    selector: 'app-root',
    styleUrl: './app.css',
    templateUrl: './app.html',
})
export class App implements AfterViewInit, OnDestroy {
    protected readonly title = signal('frontend');
    protected readonly state = signal<WorldState | null>(null); // The state signal holds the current state of the world. It starts as null.
    protected readonly resetting = signal(false); // This signal is used to disable the reset button while a reset is in progress.

    @ViewChild('worldCanvas')
    canvas!: ElementRef<HTMLCanvasElement>;

    private http = inject(HttpClient);
    private updates?: Subscription;
    private resetRequest?: Subscription;

    // Lifecycle setup starts periodic updates of the world state.
    ngAfterViewInit() {
        this.startUpdates();
    }

    // startUpdates() triggers every 20 milliseconds, sending an empty POST request to the backend
    // to advance the simulation by one step. The backend responds with the new world state, which is then applied to the frontend.
    private startUpdates() {
        this.updates = timer(0, 20)
            .pipe(
                concatMap(() => this.http.post<WorldState>(
                        'http://127.0.0.1:8000/simulation/step', {}
                    )
                )
            )
            .subscribe(state => this.applyState(state));
    }

    protected reset() {
        this.updates?.unsubscribe();
        this.resetting.set(true);

        this.resetRequest = this.http
            .post<WorldState>('http://127.0.0.1:8000/simulation/reset', {})
            .subscribe({
                next: state => this.applyState(state),
                error: error => {
                    console.error('Could not reset simulation', error);
                    this.resetting.set(false);
                    this.startUpdates();
                },
                complete: () => {
                    this.resetting.set(false);
                    this.startUpdates();
                },
            });
    }

    // applyState updates the state signal with the new world state and triggers a redraw of the canvas.
    private applyState(state: WorldState) {
        this.state.set(state);
        this.draw(state);
    }

    private draw(state: WorldState) {
        const canvas = this.canvas.nativeElement;
        const ctx = canvas.getContext('2d')!;

        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Draw food and prey on the canvas. Food is drawn as small green circles, while prey is drawn as larger red circles.

        ctx.fillStyle = 'green';

        for (const food of state.food) {
            ctx.beginPath();
            ctx.arc(food.x, food.y, 4, 0, Math.PI * 2);
            ctx.fill();
        }

        ctx.fillStyle = 'red';

        for (const prey of state.prey) {
            ctx.beginPath();
            ctx.arc(prey.x, prey.y, 8, 0, Math.PI * 2);
            ctx.fill();
        }
    }

    ngOnDestroy() {
        this.updates?.unsubscribe();
        this.resetRequest?.unsubscribe();
    }
}
