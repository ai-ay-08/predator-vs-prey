import { TestBed } from '@angular/core/testing';
import { App } from './app';

// Unit tests for the App component. These tests check if the component is created successfully and if it renders the title correctly.
// The TestBed is used to configure and create the testing module for the App component.

describe('App', () => {
    beforeEach(async () => {
        await TestBed.configureTestingModule({
            imports: [App],
        }).compileComponents();
    });

    it('should create the app', () => {
        const fixture = TestBed.createComponent(App);
        const app = fixture.componentInstance;
        expect(app).toBeTruthy();
    });

    it('should render title', async () => {
        const fixture = TestBed.createComponent(App);
        await fixture.whenStable();
        const compiled = fixture.nativeElement as HTMLElement;
        expect(compiled.querySelector('h1')?.textContent).toContain('Predator vs. Prey');
    });
});